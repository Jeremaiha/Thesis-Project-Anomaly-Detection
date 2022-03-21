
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
# from .Online import *
from dask.distributed import fire_and_forget



class OnlineManager(ManagerProtocol):

    # Life-Cycle

    def __init__(self):
        print('Start Online')
        
        full_path = os.path.realpath(__file__)
        dataDirectory = os.path.dirname(full_path) + '/v2-10Pushups.csv'
        
        self._pushups_df = pd.read_csv(dataDirectory)
        self._pushups_df = self._pushups_df.iloc[3000:].rolling(window=2000).mean()
        self._pushups_df = self._pushups_df.dropna()
        self._pushups_df = self._pushups_df.astype('float')
        self._resource = False

    def _start(self):
        print('start')

    def _run(self, data):
        print('run')
        
        Q_df = data.astype('float')
        T_df = self._pushups_df['fsr-1']

        print('Length of Q')
        print(len(Q_df))
       

        distance_profile = stumpy.mass(Q_df, T_df)
        idx = np.argmin(distance_profile)

        # Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
        Q_z_norm = stumpy.core.z_norm(Q_df.values)
        nn_z_norm = stumpy.core.z_norm(T_df.values[idx:idx+len(Q_df)])
        
        max_change = max(Q_z_norm - nn_z_norm)
        min_change = min(Q_z_norm - nn_z_norm)

        epsilon = 1.5
        if max_change < epsilon or abs(min_change) < epsilon:
            print('max change:')
            print(max_change)

            print('min change:')
            print(min_change)
            # signals differ
            self._resource = True
        else:
            # same signal
            self._resource = False

    def getResource(self):  # is detected as anomalous.
        return self._resource

    def _restart(self):
        print('restart')

    def __del__(self):
        print('Destructor call.')

    # Features