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
#%% Preloads
def preprocessTimestamp(df):
    max_stamps_in_second = 2000
    count_sampling_per_second = df.groupby('T-Sec')['T-Micro'].count()
    scalar = (max_stamps_in_second / count_sampling_per_second.iloc[0]) / max_stamps_in_second
    df['T-Micro'] = df.groupby('T-Sec')['T-Micro'].apply(lambda x: (x - x.iloc[0]) * scalar)
    
    # Calculate the elapsed time in seconds from the first row
    elapsed_time = (df['T-Sec'] - df['T-Sec'].iloc[0]) + (df['T-Micro'] - df['T-Micro'].iloc[0]) / 1000000
    
    # Add the elapsed time to the initial time of the first row, minus the time of the first row
    df['Seconds'] = (df['T-Sec'].iloc[0] - df['T-Sec'].iloc[0]) + elapsed_time
    
    df.drop(['T-Micro', 'T-Sec'], axis=1, inplace=True)

    return df
##########################
def convert_to_voltage(input_df, resistance):
        input_voltage = 3.3
        teensy_res_bit = math.pow(2, 12) # 12 bit sampling
        voltage_frame = input_df.copy()
        
        voltage_frame = voltage_frame.apply(lambda x: ((x * (input_voltage/teensy_res_bit))/resistance))
        return voltage_frame
##########################
#%% -- Load Data for Tests
stair_climb_data = pd.read_csv("sets-of-stairs-average-climb.csv")
stair_climb_data = stair_climb_data.rolling(window=500).mean().dropna()

#%% -- Load PreMethods

stair_climb_data = preprocessTimestamp(stair_climb_data)

fsr_columns = [col for col in stair_climb_data.columns if 'fsr' in col]
stair_climb_data[fsr_columns] = convert_to_voltage(stair_climb_data[fsr_columns], 1) # Resistance was tested to 800

piezo_columns = [col for col in stair_climb_data.columns if 'piezo' in col]
stair_climb_data[piezo_columns] = convert_to_voltage(stair_climb_data[piezo_columns], 1) # Resistance not tested

accelerometer_columns = [col for col in stair_climb_data.columns if 'accelerometer' in col]
stair_climb_data[accelerometer_columns] = convert_to_voltage(stair_climb_data[accelerometer_columns], 1) # Resistance not tested

#%% -- Prepare for sensors
def get_sensor_mean(input_df, sensor_prefix):
    df = input_df.copy()
    sensors_columns = [col for col in df.columns if sensor_prefix in col]
    result = df[sensors_columns].mean(axis=1)
    seconds = pd.Series(df['Seconds'])
    result = pd.concat([result, seconds], axis=1)
    result = result.rename(columns={0: sensor_prefix+'_avg_current'})
    return result
#%% -- ADF Test (FSR)
mean_df = get_sensor_mean(stair_climb_data, 'fsr')
mean_df.plot(x='Seconds', y=0)

#%% -- ADF Test (Piezoelectric)
mean_df = get_sensor_mean(stair_climb_data, 'piezo')
mean_df.plot(x='Seconds', y=0)

#%% -- ADF Test (Accelerometer)
mean_df = get_sensor_mean(stair_climb_data, 'accelerometer')
mean_df.plot(x='Seconds', y=0)

# %% test

df = stair_climb_data
def preprocessTimestamp(df):
    tempMicroDF = df[['T-Micro', 'T-Sec']]
    MaxStampsInSecond = 2000
    tempMicroDF['T-Sec'] = tempMicroDF['T-Sec'].apply(lambda x: x-df['T-Sec'].iloc[0])

    groupby_seconds = tempMicroDF['T-Micro'].groupby(tempMicroDF['T-Sec'])
    countSamplingPerSecond = groupby_seconds.describe()['count'].to_numpy().tolist()
    scalar = (MaxStampsInSecond / countSamplingPerSecond[0]) / MaxStampsInSecond

    counter = 0

    samplingsLength = len(countSamplingPerSecond)
    for indexOfSeconds in range(0, samplingsLength):
        scalar = (MaxStampsInSecond / countSamplingPerSecond[indexOfSeconds]) / MaxStampsInSecond
        counter = int(countSamplingPerSecond[indexOfSeconds])
        innerIndex = 0

        subgroup = tempMicroDF.loc[tempMicroDF['T-Sec']==indexOfSeconds, 'T-Micro']
        for idx in range(0, counter):
            subgroup.iloc[idx] = idx * scalar

        tempMicroDF.loc[tempMicroDF['T-Sec']==indexOfSeconds, 'T-Micro'] = subgroup
        
        counter = 0

    df['Seconds'] = tempMicroDF['T-Micro'] + tempMicroDF['T-Sec']
    df.drop(['T-Micro', 'T-Sec'], axis=1)

    # df = df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4","fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7", "fsr[12]":"fsr-8"})

    return df
# preprocessTimestamp(df)

# %%


# %%
