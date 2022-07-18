
import sys, os
import pandas as pd
import glob

import dask
import dask.dataframe as dd
from dask.multiprocessing import get
from ..Shared import SharedManager
from .MLManager import *
from ..Shared.PreprocessManager import *
from ..ManagerProtocol import ManagerProtocol
# from .Online import *
from dask.distributed import fire_and_forget
import math


# full_path = os.path.realpath(__file__)
# dataDirectory = os.path.dirname(full_path) + '/v2-10Pushups.csv'

# self._pushups_df = pd.read_csv(dataDirectory)
# self._pushups_df = self._pushups_df.iloc[3000:].rolling(window=2000).mean()
# self._pushups_df = self._pushups_df.dropna()
# self._pushups_df = self._pushups_df.astype('float')
class OnlineManager(ManagerProtocol):

    # Fields
    _myo_key = 'Myo'
    _microcontroller_key = 'Teensy'
    _mlManage = None
    _data_by_key = None

    # Life-Cycle

    def __init__(self):
        print('Start Online')

        self._storage_limit_by_node = dict.fromkeys([self._myo_key, self._microcontroller_key], 0)
        self._storage_limit_by_node[self._myo_key] = 640
        self._storage_limit_by_node[self._microcontroller_key] = 2000
        self._resource = False

    def _start(self):
        print('start')
        self._mlManager = MLManager()

    def _run(self, nodes_data_dict):
        print('run')
        
        # Initialize frame
        if self._data_by_key == None:
            self._data_by_key = nodes_data_dict
            return

        # Save to frames
        for node_key in nodes_data_dict.keys:
            if math.isnan(nodes_data_dict[node_key]):
                self._save_to_frames(node_key, nodes_data_dict[node_key])
        
        # Run ML detection on frames
        for node_key in self._data_by_key.keys:
            if math.isnan(self._data_by_key[node_key]):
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

    def getResource(self):  # is detected as anomalous.
        return self._resource

    def _restart(self):
        print('restart')

    def __del__(self):
        print('Destructor call.')

    # Features

    def _save_to_frames(self, data_key, data):
         # First initialization for specific table
        if self._data_by_key[data_key] == None:
            self._data_by_key[data_key] = data
            return

        # Append new data
        self._data_by_key[data_key] = self._data_by_key[data_key].append(data)

    def _detect_frames(self, data_key, data):
        data_limit = 0
        if data_key.__contains__(self._myo_key):
            data_limit = self._storage_limit_by_node[self._myo_key]

            if len(self._data_by_key[data_key]) > data_limit:
                self._mlManager._myo_detect_activity(self._data_by_key[data_key])
                self._data_by_key[data_key] = None

        elif data_key.__contains__(self._microcontroller_key):
            data_limit = self._storage_limit_by_node[self._microcontroller_key]

            if len(self._data_by_key[data_key]) > data_limit/2 - 100 and len(self._data_by_key[data_key]) > data_limit/2 + 100:
                self._mlManager._teensy_detect_anomaly(self._data_by_key[data_key])

            if len(self._data_by_key[data_key]) > data_limit:
                self._mlManager._teensy_detect_activity(self._data_by_key[data_key])

                self._data_by_key[data_key] = None