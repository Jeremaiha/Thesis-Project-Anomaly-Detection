#%% Hs - Wearable Activity Effects on Sensors (FSR, Piezo, Accelerometer)
#   Author: German Shiklov
#   Open University - Master's Degree.
#      
####################################
#%% -- Imports
import math
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

#%% -- Load Data for Tests
stair_climb_data = pd.read_csv("sets-of-stairs-average-climb.csv")
stair_climb_data = stair_climb_data.rolling(window=500).mean().dropna()

## -- Load PreMethods
def convert_to_voltage(input_df, resistance):
        input_voltage = 3.3
        teensy_res_bit = math.pow(2, 12)
        voltage_frame = input_df.copy()
        
        voltage_frame = voltage_frame.apply(lambda x: (x * (input_voltage/teensy_res_bit)/resistance))
        return voltage_frame

fsr_columns = [col for col in stair_climb_data.columns if 'fsr' in col]
stair_climb_data = convert_to_voltage(stair_climb_data[fsr_columns], 800)
#%% -- ADF Test (FSR)
# stair_climb_data['fsr[2]'].plot()

def get_sensor_mean(input_df, search_key):
    df = input_df.copy()
    fsr_columns = [col for col in df.columns if search_key in col]
    result = df[fsr_columns].mean(axis=1)    
    return result

mean_df = get_sensor_mean(stair_climb_data, 'fsr')
mean_df.plot()

# Define the hypothesis
null_hypothesis = "The time-series data is stationary."

# Collect time-series data

#%% -- ADF Test (Piezoelectric)
print()

#%% -- ADF Test (Accelerometer)
print()