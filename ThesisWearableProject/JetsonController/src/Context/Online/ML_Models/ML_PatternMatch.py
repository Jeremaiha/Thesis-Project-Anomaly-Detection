#%%
import stumpy
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time
from .ML_ModelProtocol import *
from ...SandboxStates import *
import os

class ML_PatternMatch(ML_ModelProtocol):
    def __init__(self):
        self._state = ModelState.Start
        self._input = None
        self._processed_data = None
        self._predictions = dict()
        self.epsilon = 1.5
        self.csv_files = []
        self.current_directory = os.path.dirname(os.path.abspath(__file__))
        self.data_directory = os.path.join(self.current_directory, "DataSample/")
        
        if os.path.exists(self.data_directory) and os.path.isdir(self.data_directory):
            for filename in os.listdir(self.data_directory):
                if filename.endswith(".csv"):
                    self.csv_files.append(os.path.join(self.data_directory, filename))
                    print('Found csv: '+ filename)
        self.pushups_df = pd.read_csv(self.csv_files.pop(0)) # pushups
        self.pushups_df = self.pushups_df.iloc[2000:36000].rolling(window=1000).mean().dropna()
        
    def _feed_with_data(self, data) -> bool:
        if data is None:
            self._state = ModelState.Blocked
            return False
        self._input = data
        self._state = ModelState.Complutable
        
    def _assemble(self) -> bool:
        if self._state is not ModelState.Complutable:
            return False
        self.Q_df = self._input[TermToSensors.CSVData]
        self.Q_df = self.Q_df['fsr-0']
        # self.Q_df = self._input[TermToSensors.CSVData].mean(axis=1)
        self.T_df = self.pushups_df['fsr-5']
        
        self.distance_profile = stumpy.mass(self.Q_df, self.T_df)
        self._state = ModelState.Computing
        return True

    def _predict(self) -> dict:
        idx = np.argmin(self.distance_profile)

        # Z-normalize the subsequences
        Q_z_norm = stumpy.core.z_norm(self.Q_df.values)
        nn_z_norm = stumpy.core.z_norm(self.T_df.values[idx:idx + len(self.Q_df)])

        max_change = max(Q_z_norm - nn_z_norm)
        min_change = min(Q_z_norm - nn_z_norm)

        # Check if the pattern matches within the given threshold
        self._predictions[SystemState.Pushup] = 1.0 if max_change < self.epsilon or abs(min_change) < self.epsilon else 0.0
        self._state = ModelState.Done
        return self._predictions

    def __del__(self):
        pass

    @property
    def state(self) -> ModelState:
        return self._state

    # Features
    def some_feature_method(self):
        pass
