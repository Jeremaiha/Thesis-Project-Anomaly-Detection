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


class ML_PatternMatch(ML_ModelProtocol):
    def __init__(self):
        self._state = ModelState.Start
        self._input = None
        self._processed_data = None
        self._predictions = dict()
        self.epsilon = 1.5

    def _feed_with_data(self, data) -> None:
        self._input = data
        self.pushups_df = pd.read_csv(data['walk_file'])
        self.pushups_df = self.pushups_df.iloc[2000:36000].rolling(window=1000).mean().dropna()
        self.Q_df = self.pushups_df['fsr-2'].iloc[data['Q_start']:data['Q_end']]
        self.T_df = self.pushups_df['fsr-5'].iloc[data['T_start']:data['T_end']]
        self.distance_profile = stumpy.mass(self.Q_df, self.T_df)

    def _assemble(self) -> None:
        pass

    def _predict(self) -> dict:
        idx = np.argmin(self.distance_profile)

        # Z-normalize the subsequences
        Q_z_norm = stumpy.core.z_norm(self.Q_df.values)
        nn_z_norm = stumpy.core.z_norm(self.T_df.values[idx:idx + len(self.Q_df)])

        max_change = max(Q_z_norm - nn_z_norm)
        min_change = min(Q_z_norm - nn_z_norm)

        # Check if the pattern matches within the given threshold
        if max_change < self.epsilon or abs(min_change) < self.epsilon:
            self._predictions['pattern_match'] = True
        else:
            self._predictions['pattern_match'] = False

        return self._predictions

    def __del__(self):
        pass

    @property
    def state(self) -> ModelState:
        return self._state

    # Features
    def some_feature_method(self):
        pass
