#%% Hf - Wearable FSR with Different Formation Versions
#   Author: German Shiklov
#   Open University - Master's Degree.
#      
####################################
#%% -- Imports
import math
import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller
import matplotlib.pyplot as plt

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
def prepare_data(key, noProcess=False, wind=500):
    df = pd.read_csv(key)
    df = df.rolling(window=wind).mean().dropna()
    if noProcess:
        df = preprocessTimestamp(df)

    fsr_columns = [col for col in df.columns if 'fsr' in col]
    df[fsr_columns] = convert_to_voltage(df[fsr_columns], 1)
    filtered_columns = fsr_columns.copy()
    for column in fsr_columns:
        print(df[column].max())
        if df[column].max() > 3.4 or df[column].min() < 0.1:
            filtered_columns.remove(column)
    df[filtered_columns]
    df = df[filtered_columns]
    return df

def plot_data(data_frames, file_names):
    fig, axs = plt.subplots(len(data_frames), 1, figsize=(10, 8))
    for i, data_frame in enumerate(data_frames):
        axs[i].plot(data_frame)
        axs[i].set_title(file_names[i])
    plt.tight_layout()
    plt.show()

freeFallBook = prepare_data("./FreeFall-Book.csv")
legKick = prepare_data("./LegKick.csv")
freeFall2Liter = prepare_data("./FreeFall-2liter.csv", True, wind=1000)

plot_data([freeFallBook, freeFall2Liter, legKick], ["FreeFallBook", "FreeFall2Liter", "LegKick"])



# %%
