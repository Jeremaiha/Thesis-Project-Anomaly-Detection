import sys, os
import pandas as pd
import glob

import dask
import dask.dataframe as dd
from dask.multiprocessing import get
from ..Shared import SharedManager
from ..Shared.MLManager import *
from ..Shared.PreprocessManager import *
from ..ManagerProtocol import ManagerProtocol
from .OfflineGlobals import *
from dask.distributed import fire_and_forget


class OfflineManager(ManagerProtocol):

    # Fields
    # _sharedManager: SharedManager
    # Life-Cycle
    # _mlManager = MLManager.MLManager()
    _futures = []
    
    def __init__(self, client):
        print('Offline Manager')
        full_path = os.path.realpath(__file__)
        self._dataDirectory = os.path.dirname(full_path) + '/Data/'
        self._client = client
        # self._preprocessManager = PreprocessManager(client)
        # self._mlManager = MLManager(client)

    def _start(self):
        print('Started Offline Manager..')
        futureReads = read_all_offline_data(self._client)
        computeStatistics(futureReads)
        preprocessed_df = self._client.gather(futurePreprocess)
        # self._preprocessManager.start()
        # self._mlManager.start()
        # processML = self._client.submit(self.read_data)
        # _futures.append(processML)
        # self.run()

    def _run(self):
        futureReads = read_all_offline_data(self._client)
        futurePreprocess = self._preprocessManager.run(futureReads)

        # preprocessed_df = futureReads
        preprocessed_df = self._client.gather(futurePreprocess)
        
        print('Preprocessed Results')
        print(type(preprocessed_df))
        print(preprocessed_df)
        print(preprocessed_df[['fsr[1]','fsr[2]']])

        self._mlManager.run(preprocessed_df)

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')


    # Features    

    def getFutureTasks(self):
        return _futures

    def computeML(self, result):
        print('Compute ML..' + result)

    def store(self, result):
        print('Store..' + result)

    def requestTaskGraph(self, inputData) -> dict:
        return self._mlManager.requestTaskGraph(inputData)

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
