
#%% Imports
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

#%%
walk_frames = []
walk_frames.append(pd.read_csv('./Walk/01_Walk_Home.csv'))
walk_frames.append(pd.read_csv('./Walk/02_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/03_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/04_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/05_Travel.csv'))

#%% Convert Sensors
def convertSensor(sensorValue):
    boardVoltage = 3.3
    arduinoRB = 2^10 # Resolution Bits
    teensyRB = 2^12  # Resolution Bits
    value = sensorValue * boardVoltage / teensyRB
    approx_resistance = 700
    return value / approx_resistance

def preprocessSensorsToCurrent(data):
    convertedData = data
    convertedData.drop(columns=['Timestamp'])
    convertedData = data.apply(convertSensor)
    # print(convertedData.head())
    # convertedData['fsr-1'].iloc[20000:70000].plot()
    # convertedData['piezo'].iloc[20000:70000].rolling(2000).median().plot()
    convertedData['piezo'].iloc[20000:70000].rolling(1000, win_type='blackman').sum().plot()


#%% Test convertion
obj = walk_frames[3]
preprocessSensorsToCurrent(obj)

# %%
