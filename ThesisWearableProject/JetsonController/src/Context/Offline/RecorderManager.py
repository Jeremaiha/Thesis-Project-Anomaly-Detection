import sys, os
import pandas as pd
import glob
from ..Shared import NodesManager
from ..ManagerProtocol import ManagerProtocol
import math
from ..SandboxStates import TermToSensors

class RecorderManager(ManagerProtocol):

    # Life-Cycle

    def __init__(self):
        self._data_by_key = None
        self._storage_limit_by_node = {}

    def _start(self):
        self._storage_limit_by_node = dict.fromkeys([TermToSensors.Myo_EMG.value, TermToSensors.Myo_Motion.value, TermToSensors.Teensy.value], 0)
        self._storage_limit_by_node[TermToSensors.Myo_Motion.value] = 150# 30 frames per second
        self._storage_limit_by_node[TermToSensors.Myo_EMG.value] = 150# 30 frames per second
        self._storage_limit_by_node[TermToSensors.Teensy.value] = 10000# 2k frames per second

    def _run(self, nodes_data_dict):
        # For first run, initiate with new dict.
        if self._data_by_key == None:
            self._data_by_key = nodes_data_dict
            return

        for node_key in nodes_data_dict.keys():
            # if nodes_data_dict[node_key] == None:
            self._handle_data_save(node_key, nodes_data_dict[node_key])            

    def _restart(self):
        self._start()
        
    def __del__(self):
        self._data_by_key = None
        self._storage_limit_by_node = None

    # Features    

    def _handle_data_save(self, data_key, data):
        # First initialization for specific table
        # print('Dict Offline:')
        # print(self._data_by_key)
        # print(data_key)

        try:
            if self._data_by_key[data_key] == None:
                self._data_by_key[data_key] = data
                return
        except:
            pass

        # Append new data
        self._data_by_key[data_key] = self._data_by_key[data_key].append(data)
        
        data_limit = 0
        if data_key == TermToSensors.Myo_EMG.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Myo_EMG.value]
        elif data_key == TermToSensors.Myo_Motion.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Myo_Motion.value]
        elif data_key == TermToSensors.Teensy.value:
            data_limit = self._storage_limit_by_node[TermToSensors.Teensy.value]

        if data_limit > 0 and len(self._data_by_key[data_key]) > data_limit:
            csv_current_path = './' + str(data_key) + '.csv'
            try:
                pd.read_csv(csv_current_path, nrows=1) # Check if exists to init first time the csv. Optimization: only first row. Later check with Data folder.
                self._data_by_key[data_key].to_csv(csv_current_path, mode='a', index=True, header=False)
            except:
                self._data_by_key[data_key].to_csv(csv_current_path, mode='w', index=True, header=True)

            self._data_by_key[data_key] = None
