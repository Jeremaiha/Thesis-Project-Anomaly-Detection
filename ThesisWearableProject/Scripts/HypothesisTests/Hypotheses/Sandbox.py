#%% Imports
import numpy as np
import pandas as pd


#%% Methodos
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

#%%
def convert_to_voltage(input_df, resistance):
        input_voltage = 3.3
        teensy_res_bit = math.pow(2, 12) # 12 bit sampling
        voltage_frame = input_df.copy()
        
        voltage_frame = voltage_frame.apply(lambda x: ((x * (input_voltage/teensy_res_bit))/resistance))
        return voltage_frame
