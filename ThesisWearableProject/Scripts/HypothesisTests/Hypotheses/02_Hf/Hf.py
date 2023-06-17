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
    max_stamps_in_second = 4000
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
    return df

walk_v1 = prepare_data("./04_Office_Walk.csv").iloc[10000:37000]
walk_v2 = prepare_data("./03_Office_Walk.csv")
walk_v3 = prepare_data("walk-slow-clearSurface-noSteep.csv", True, wind=1000)

fsr_columns_v1 = [col for col in walk_v1.columns if 'fsr' in col]
walk_v1[fsr_columns_v1] = convert_to_voltage(walk_v1[fsr_columns_v1], 1) # Resistance was tested to 800

fsr_columns_v3 = [col for col in walk_v3.columns if 'fsr' in col]
walk_v3[fsr_columns_v3] = convert_to_voltage(walk_v3[fsr_columns_v3], 1) # Resistance not tested


#%% -- Load PreMethods
def _is_signal_saturated(data):
    number_of_rows = data.shape[0]
    window = 100
    count = 0
    for index in range(0, number_of_rows-window, 500):
        subframe = data.iloc[index : index+window]
        std = np.std(subframe)
        for value in subframe:
            if abs(value - subframe.mean()) > std:
                count += 1
    return count > 0

def view_non_saturated(input_df, x='Seconds'):
    num_rows = 3
    num_cols = 3
    fig, axes = plt.subplots(num_rows, num_cols, figsize=(15, 10))

    # Flatten the axes array to simplify indexing
    axes = axes.flatten()

    # Loop over all FSR keys and plot non-saturated signals
    fsr_keys = [key for key in input_df.keys() if 'fsr' in key]
    for i, key in enumerate(fsr_keys):
        obj = input_df[key]
        row = i // num_cols
        col = i % num_cols
        axes[i].plot(input_df[x], obj)
        axes[i].set_title(key)        

    # Hide unused subplots
    for i in range(len(fsr_keys), num_rows * num_cols):
        axes[i].axis('off')
        
    plt.show()

view_non_saturated(walk_v1, 'Timestamp');
view_non_saturated(walk_v2, 'Timestamp');
view_non_saturated(walk_v3);

#%% -- Prepare for average sensors walk
def get_sensor_mean(input_df, sensor_prefix, key):
    df = input_df.copy()
    sensors_columns = [col for col in df.columns if sensor_prefix in col]
    result = df[sensors_columns].mean(axis=1)
    seconds = pd.Series(df[key])
    result = pd.concat([result, seconds], axis=1)
    result = result.rename(columns={0: sensor_prefix+'_avg_current'})
    return result

#%%
avg_fsr_v1 = get_sensor_mean(walk_v1, 'fsr', 'Timestamp')
avg_fsr_v2 = get_sensor_mean(walk_v2, 'fsr', 'Timestamp')
avg_fsr_v3 = get_sensor_mean(walk_v3, 'fsr', 'Seconds')
#%%

def show_avg_signals():
    fig, axes = plt.subplots(nrows=3, ncols=1, figsize=(10,12))

    # Plot the first mean FSR value
    mean_df1 = get_sensor_mean(walk_v1, 'fsr', 'Timestamp')
    axes[0].plot(mean_df1['Timestamp'], mean_df1['fsr_avg_current'])
    axes[0].set_title('walk_v1')

    # Plot the second mean FSR value
    mean_df2 = get_sensor_mean(walk_v2, 'fsr', 'Timestamp')
    axes[1].plot(mean_df2['Timestamp'], mean_df2['fsr_avg_current'])
    axes[1].set_title('walk_v2')

    # Plot the third mean FSR value
    mean_df3 = get_sensor_mean(walk_v3, 'fsr', 'Seconds')
    axes[2].plot(mean_df3['Seconds'], mean_df3['fsr_avg_current'])
    axes[2].set_title('walk_v3')

    # Add x-axis label
    fig.text(0.5, 0.04, 'Time (s)', ha='center')

    # Add y-axis label
    fig.text(0.04, 0.5, 'Mean FSR Value', va='center', rotation='horizontal')

    plt.tight_layout()
    plt.show()
    
show_avg_signals()
#%%
table = walk_v3.loc[(walk_v3['Seconds'] >= 20) & (walk_v3['Seconds'] <= 30), ['Seconds', 'fsr[2]']]

x = walk_v3['Seconds']
y = walk_v3['fsr[2]']

plt.plot(x, y)
plt.xlabel('Seconds')
plt.ylabel('fsr[2]')
plt.title('Plot of fsr over time')
plt.show()


#%% -- Test Hypothesis
from statsmodels.tsa.stattools import adfuller, kpss, zivot_andrews
from statsmodels.stats.diagnostic import acorr_ljungbox

def evaluate_hypothesis(x):
    # Augmented Dickey-Fuller (ADF) test
    adf_statistic, p_value, _, _, _, _ = adfuller(x, maxlag=500)

    print("ADF Statistic:", adf_statistic)
    print("p-value:", p_value)
    alpha = 0.05
    if p_value < alpha:
        print("ADF: Reject the null hypothesis.")
    else:
        print("ADF: Fail to reject the null hypothesis.")

    # Kwiatkowski-Phillips-Schmidt-Shin (KPSS) test
    kpss_statistic, p_value, _, _ = kpss(x, nlags=2000)

    print("KPSS Statistic:", kpss_statistic)
    print("p-value:", p_value)
    alpha = 0.05
    if p_value < alpha:
        print("KPSS: Reject the null hypothesis.")
    else:
        print("KPSS: Fail to reject the null hypothesis.")

    # Zivot-Andrews test for trend stationarity
    za_statistic, p_value, _, _, _ = zivot_andrews(x)

    print("ZA Statistic:", za_statistic)
    print("p-value:", p_value)
    alpha = 0.05
    if p_value < alpha:
        print("ZA: Reject the null hypothesis.")
    else:
        print("ZA: Fail to reject the null hypothesis.")

    # Ljung-Box test for autocorrelation
    lb_statistic, p_value = acorr_ljungbox(x, lags=2000, return_df=False)

    print("Ljung-Box Statistic:", lb_statistic[0])
    print("p-value:", p_value[0])
    alpha = 0.05
    if p_value[0] < alpha:
        print("Ljung-Box: Reject the null hypothesis.")
    else:
        print("Ljung-Box: Fail to reject the null hypothesis.")

#%%
from joblib import Parallel, delayed
import warnings
import threading

# Create a lock
lock = threading.Lock()

def evaluate_hypotheses_over_columns(input_df):
    obj = input_df['fsr_avg_current']
    results = []
    results_lock = lock

    def evaluate_column(column):
        print(f"Evaluating hypothesis tests for {column}")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                result = evaluate_hypothesis(input_df[column])
                with results_lock:
                    results.append(result)
            except Exception as e:
                print(f"An error occurred while evaluating hypothesis tests for {column}: {e}")

    Parallel(n_jobs=-1)(
        delayed(evaluate_column)(column) for column in input_df.columns
    )

    return pd.DataFrame(results)
#%%
evaluate_hypothesis(avg_fsr_v1['fsr_avg_current'].iloc[0:10000])
evaluate_hypothesis(avg_fsr_v3['fsr_avg_current'].iloc[0:10000])

# %%
