import sys, os
import pandas as pd
import glob

import dask
import dask.dataframe as dd
from dask.multiprocessing import get
from ..Shared import SharedManager
from ..Shared.PreprocessManager import *
from ..ManagerProtocol import ManagerProtocol
from .OfflineGlobals import *
from dask.distributed import fire_and_forget
import math

class OfflineManager(ManagerProtocol):

    # Fields
    
    _myo_key = 'Myo'
    _microcontroller_key = 'Teensy'
    _data_by_key = None
    _storage_limit_by_node = {}

    # Life-Cycle

    def __init__(self):
        print('Offline Manager')
        full_path = os.path.realpath(__file__)
        self._dataDirectory = os.path.dirname(full_path) + '/Data/'
      
        self._storage_limit_by_node = dict.fromkeys([self._myo_key, self._microcontroller_key], 0)
        self._storage_limit_by_node[self._myo_key] = 1280
        self._storage_limit_by_node[self._microcontroller_key] = 2000
    
    def _start(self):
        print('Started Offline Manager..')
        # futureReads = read_all_offline_data(self._client)
        # computeStatistics(futureReads)
        # preprocessed_df = self._client.gather(futurePreprocess)
      
    def _run(self, nodes_data_dict):
        # For first run, initiate with new dict.
        if self._data_by_key == None:
            self._data_by_key = nodes_data_dict
            return

        for node_key in nodes_data_dict.keys():
            # if nodes_data_dict[node_key] == None:
            self._handle_data_save(node_key, nodes_data_dict[node_key])
            print('Handled' + node_key)

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')


    # Features    

    def _handle_data_save(self, data_key, data):
        # First initialization for specific table
        print('Dict Offline:')
        print(self._data_by_key)
        print(data_key)

        try:
            if self._data_by_key[data_key] == None:
                self._data_by_key[data_key] = data
                return
        except:
            print('Not none.')

        # Append new data
        self._data_by_key[data_key] = self._data_by_key[data_key].append(data)
        
        data_limit = 0
        if data_key.__contains__(self._myo_key):
            data_limit = self._storage_limit_by_node[self._myo_key]
        elif data_key.__contains__(self._microcontroller_key):
            data_limit = self._storage_limit_by_node[self._microcontroller_key]

        if data_limit > 0 and len(self._data_by_key[data_key]) > data_limit:
            csv_current_path = './' + data_key + '.csv'
            try:
                pd.read_csv(csv_current_path, nrows=1) # Check if exists to init first time the csv. Optimization: only first row. Later check with Data folder.
                self._data_by_key[data_key].to_csv(csv_current_path, mode='a', index=True, header=False)
            except:
                self._data_by_key[data_key].to_csv(csv_current_path, mode='w', index=True, header=True)

            self._data_by_key[data_key] = None

##########

    def read_data(self):
        # Read all files in data-directory.
        
        print(self._dataDirectory)

        dataset_file_names = [f for f in os.listdir(self._dataDirectory) if f.endswith('.csv')]
        dataset_file_names = list(map(lambda file_name: self._dataDirectory + file_name, dataset_file_names))
        
        ddf = dd.read_csv(dataset_file_names)

        print(ddf)
        # dataset_file_names = glob.glob('*.*')
        # print(dataset_file_names)
        # for filename in dataset_file_names:            
        #     # df = pd.read_csv(self._dataDirectory + filename)
        #     df = pd.read_csv(filename)
        #     print(df.head())
        # dataset_file_names
