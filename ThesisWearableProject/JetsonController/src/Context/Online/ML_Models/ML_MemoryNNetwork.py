#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time
import abc
import ML_ModelProtocol

class ML_MemoryNNetwork(ML_ModelProtocol):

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
