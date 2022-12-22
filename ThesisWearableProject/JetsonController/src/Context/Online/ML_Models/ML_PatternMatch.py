#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time
import ML_ModelProtocol


class ML_PatternMatch(ML_ModelProtocol):

    # Life Cycle
    def __init__(self):
        self

    def _feed_with_data(self, data) -> None:
        pass
    
    def _assemble(self) -> None:
        pass

    def _predict(self) -> dict:
        pass

    def __del__(self):
        pass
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