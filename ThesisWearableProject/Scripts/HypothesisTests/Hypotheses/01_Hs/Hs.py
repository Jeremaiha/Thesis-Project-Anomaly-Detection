#%% Hs - Wearable Activity Effects on Sensors (FSR, Piezo, Accelerometer)
#   Author: German Shiklov
#   Open University - Master's Degree.
#      
####################################
#%% -- Imports
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

#%% -- Load Data for Tests
df = pd.read_csv("sets-of-stairs-average-climb.csv")

#%% -- ADF Test (FSR)

# Define the hypothesis
null_hypothesis = "The time-series data is stationary."

# Collect time-series data

#%% -- ADF Test (Piezoelectric)
print()

#%% -- ADF Test (Accelerometer)
print()