import sys, os
import pandas as pd
import glob
from .MLManager import MLManager
from ..ManagerProtocol import ManagerProtocol
from ..SandboxStates import TermToSensors, SystemState
import math
from ..RingBuffer import RingBuffer

class CoreManager(ManagerProtocol):

    # Life-Cycle

    def __init__(self):
        self._mlManager = None
        self._data_by_key = None
        self._storage_limit_by_node = dict.fromkeys([TermToSensors.Myo_EMG.value, TermToSensors.Myo_Motion.value, TermToSensors.Teensy.value], 0)
        self._storage_limit_by_node[TermToSensors.Myo_EMG.value] = 640
        self._storage_limit_by_node[TermToSensors.Myo_Motion.value] = 640
        self._storage_limit_by_node[TermToSensors.Teensy.value] = 2000
        self._detection_state = SystemState.Unrecognized

    def _start(self):
        self._mlManager = MLManager()
        self._mlManager._start()

    def _run(self, nodes_data_dict):        
        # Initialize frame
        if self._data_by_key == None:
            self._data_by_key = nodes_data_dict
            return

        if len(nodes_data_dict) < 1:
            # Might compute in background
            return

        # Save to frames
        for node_key in TermToSensors:
            if nodes_data_dict[node_key] is not None:
                self._save_to_frames(node_key, nodes_data_dict[node_key])
        
        self._mlManager._run()

        # Run ML detection on frames
        # for node_key in TermToSensors:
        #     if self._data_by_key[node_key] is not None:
        #         self._detect_frames(node_key, self._data_by_key[node_key])

    def _restart(self):
        self.__init__()
        self._start()

    def __del__(self):
        self._mlManager = None
        self._data_by_key = None

    # Features

    def current_system_state(self):  # is detected as anomalous.
        latest_classification = self._mlManager.most_relevent_classification()
        if latest_classification is not None:
            self._detection_state = latest_classification
        return self._detection_state

    def _save_to_frames(self, data_key, data):
         # First initialization for specific table
        if self._data_by_key[data_key] is None:
            self._data_by_key[data_key] = RingBuffer(self._storage_limit_by_node[data_key])            
            
        # Append new data
        map(lambda row: self._data_by_key[data_key].enqueue(row), data.values.tolist()) # Note: If data exceeds RB size, then adaptation is neccessary.