import sys, os
import pandas as pd
import glob
from .MLManager import MLManager
from ..ManagerProtocol import ManagerProtocol
from ..SandboxStates import TermToSensors
import math
from ..RingBuffer import RingBuffer

class CoreManager(ManagerProtocol):

    # Fields
    _mlManager = None
    _data_by_key = None

    # Life-Cycle

    def __init__(self):
        print('Start Online')

        self._storage_limit_by_node = dict.fromkeys([TermToSensors.Myo_EMG.value, TermToSensors.Myo_Motion.value, TermToSensors.Teensy.value], 0)
        self._storage_limit_by_node[TermToSensors.Myo_EMG.value] = 640
        self._storage_limit_by_node[TermToSensors.Myo_Motion.value] = 640
        self._storage_limit_by_node[TermToSensors.Teensy.value] = 2000
        self._detection_state = None

    def _start(self):
        print('start')
        self._mlManager = MLManager()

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
        
        # Run ML detection on frames
        for node_key in TermToSensors:
            if self._data_by_key[node_key] is not None:
                self._detect_frames(node_key, self._data_by_key[node_key])

        # -----
        # Q_df = data.astype('float')
        # T_df = self._pushups_df['fsr-1']

        # print('Length of Q')
        # print(len(Q_df))
       
        # distance_profile = stumpy.mass(Q_df, T_df)
        # idx = np.argmin(distance_profile)

        # # Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
        # Q_z_norm = stumpy.core.z_norm(Q_df.values)
        # nn_z_norm = stumpy.core.z_norm(T_df.values[idx:idx+len(Q_df)])
        
        # max_change = max(Q_z_norm - nn_z_norm)
        # min_change = min(Q_z_norm - nn_z_norm)

        # epsilon = 1.5
        # if max_change < epsilon or abs(min_change) < epsilon:
        #     print('max change:')
        #     print(max_change)

        #     print('min change:')
        #     print(min_change)
        #     # signals differ
        #     self._resource = True
        # else:
        #     # same signal
        #     self._resource = False

    def getDetection(self):  # is detected as anomalous.
        return self._detection_state

    def _restart(self):
        print('restart')

    def __del__(self):
        print('Destructor call.')

    # Features

    def _save_to_frames(self, data_key, data):
         # First initialization for specific table
        if self._data_by_key[data_key] is None:
            self._data_by_key[data_key] = RingBuffer(self._storage_limit_by_node[data_key])            
            
        # Append new data
        map(lambda row: self._data_by_key[data_key].enqueue(row), data.values.tolist()) # Note: If data exceeds RB size, then adaptation is neccessary.

    def _detect_frames(self, data_key, data):
        data_limit = 0
        if data_key == TermToSensors.Myo_EMG.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Myo_EMG.value]

            if len(self._data_by_key[data_key]) > data_limit:
                self._mlManager._myo_detect_activity(self._data_by_key[data_key])
                self._data_by_key[data_key] = None
        
        elif data_key == TermToSensors.Myo_Motion.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Myo_Motion.value]

            if len(self._data_by_key[data_key]) > data_limit:
                self._mlManager._myo_detect_activity(self._data_by_key[data_key])
                self._data_by_key[data_key] = None

        elif data_key == TermToSensors.Teensy.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Teensy.value]

            if len(self._data_by_key[data_key]) > data_limit/2 - 100 and len(self._data_by_key[data_key]) > data_limit/2 + 100:
                self._mlManager._teensy_detect_anomaly(self._data_by_key[data_key])

            if len(self._data_by_key[data_key]) > data_limit:
                self._mlManager._teensy_detect_activity(self._data_by_key[data_key])

                self._data_by_key[data_key] = None