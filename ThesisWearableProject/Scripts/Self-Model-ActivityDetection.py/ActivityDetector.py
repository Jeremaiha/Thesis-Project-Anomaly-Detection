
#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time
from statsmodels.tsa.seasonal import seasonal_decompose

#%% Read Offline Data..

# offlineStream = pd.read_csv('./04_Office_Walk.csv')
offlineStream = pd.read_csv('./walk-slow-clearSurface-noSteep.csv')
# offlineStream = offlineStream[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']].rolling(window=300).mean().dropna()
offlineStream = offlineStream[['fsr[0]', 'fsr[1]', 'fsr[2]', 'fsr[3]', 'fsr[8]', 'fsr[10]','fsr[12]']].rolling(window=300).mean().dropna()
# offlineStream = offlineStream.iloc[20000:70000]
offlineStream.plot()
#%%
avg_walk_v2 = offlineStream.mean(axis=1)
avg_walk_v2 = avg_walk_v2.reset_index(name='Mean-Walk')
avg_walk_v2['Mean-Walk'].plot()
# %%
def convert_to_voltage(data_frame, resistance):
    # key = data_frame.columns[0]
    input_voltage = 3.3
    teensy_res_bit = math.pow(2, 12)
    voltage_frame = data_frame.copy()
    
    voltage_frame = voltage_frame.apply(lambda x: (x * (input_voltage/teensy_res_bit)/resistance))
    return voltage_frame

def is_signal_saturated(data):
    number_of_rows = data.shape[0]
    window = 100
    
    for index in range(0, number_of_rows-window, 1):
        subframe = data.iloc[index : index+window]
        mean = subframe.mean()
        if mean < 10:
            return True
    return False


def is_signal_noise(data):
    number_of_rows = data.shape[0]
    window = 100
    max_fsr_limit = 4095
    min_fsr_limit = 0
    former_mean = 0 
    same_signal = 0
    for index in range(0, number_of_rows-window, window):
        subframe = data.iloc[index : index+window]
        mean = subframe.mean()
        if subframe.max() > max_fsr_limit or subframe.min() < min_fsr_limit or mean < 10:
            return True
        if former_mean == -1 or former_mean != mean:
            former_mean = mean
        elif former_mean == mean:
            same_signal += 1

    if same_signal > 5:
        return True

    return False

def get_sanity_keys(data, keys):
    return ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4']
    result = keys.copy()
    return result # for later removal
    for key in keys:
        # start = time.time()
        isNoise = is_signal_noise(data[key]) or is_signal_saturated(data[key])
        # end = time.time()
        # print("The time of execution of above program is :", end-start)

        if isNoise:
            result.remove(key)

    return result

def is_fsr_key(key):
    return str.__contains__(key, 'fsr')

def score_activity_idle_via_pct(pct_frame):
    x = np.arange(0, 1, 0.001)
    y = expon.cdf(x, 0, 0.00001)
    y = 1-y
    epsilon = 0.01
    subframe_min = abs(pct_frame.min())
    subframe_max = pct_frame.max()
    subframe_max_change = subframe_max if subframe_max > subframe_min else subframe_min
    result = np.where(np.logical_and(x >= subframe_max_change-epsilon, x <= subframe_max_change+epsilon))
    if len(result[0]) == 0:
        return 0
    distribution_index = result[0][0]
    return y[distribution_index]

def score_activity_idle_via_MW(fifo_frame):
    number_of_rows = fifo_frame.shape[0]
    inner_window_length = 10
    x = np.arange(0, 100, 0.01)
    y = expon.cdf(x, 0, 50)
    epsilon = 1
    min_frame_score = 1

    for i in range(0, number_of_rows-inner_window_length, inner_window_length):
        window_frame = fifo_frame.iloc[i:i+inner_window_length]        
        window_mean = window_frame.mean()
        dist_max = int(fifo_frame.max() - window_mean)
        dist_min = int(window_mean - fifo_frame.min())
        dist_greatest = dist_max if dist_max > dist_min else dist_min

        if dist_greatest >= 100:
            min_frame_score = 0
        result = np.where(np.logical_and(x >= dist_greatest-epsilon, x <= dist_greatest+epsilon))
        if len(result[0])==0:
            continue
        distribution_index = result[0][0]
        min_frame_score = min(min_frame_score, y[distribution_index])
        # print(min_frame_score)
    
    return min_frame_score

def scan_stream_idle(data_frame):
    number_of_rows = data_frame.shape[0]
    fifo_length = 2000
    score_df = None
    count = 0
    all_keys = list(data_frame.columns)
    fsr_keys = list(filter(is_fsr_key, all_keys))
    
    for fifo_index in range(0, number_of_rows-fifo_length, 10):
        start = time.time()
        print('index: ' + str(fifo_index))
        fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]
        filtered_fsr_keys = get_sanity_keys(fifo_frame.iloc[int(fifo_frame.shape[0]/2) + int(fifo_frame.shape[0]/4):], fsr_keys)
        fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
        min_score = 1
        for fsr_key in filtered_fsr_keys:
            outlierFrame = fifo_frame[fsr_key].rolling(window=200).mean().dropna()
            pct_frame = outlierFrame.pct_change(periods=200)
            current_score = score_activity_idle_via_pct(pct_frame)
            # current_score = score_activity_idle_via_MW(outlierFrame)
            min_score = min(current_score, min_score)
        data = [[min_score]]
        # fsr_key = 'fsr-1'
        # outlierFrame = fifo_frame[fsr_key].rolling(window=200).mean().dropna()
        # min_score = score_activity_idle_MW(outlierFrame)
        # data = [[min_score]]
        row = pd.DataFrame(data, columns=['Activity-Idle'])
        
        if score_df is None:
            score_df = row
        else:
            score_df = score_df.append(row)
        
        end = time.time()
        print("The time of execution of above program is :", end-start)
    
    return score_df

def scan_stream_activity_walk(data_frame):
    number_of_rows = data_frame.shape[0]
    fifo_length = 2000
    score_df = None
    count = 0
    all_keys = list(data_frame.columns)
    fsr_keys = list(filter(is_fsr_key, all_keys))
    
    for fifo_index in range(0, number_of_rows-fifo_length, 1):
        start = time.time()
        print('index: ' + str(fifo_index))
        fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]
        filtered_fsr_keys = get_sanity_keys(fifo_frame.iloc[int(fifo_frame.shape[0]/2) + int(fifo_frame.shape[0]/4):], fsr_keys)
      
        fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
        seas_decom_prob_walk_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
        frame_agreement_score = 0
        frame_decompose_score = 0
        for fsr_key in filtered_fsr_keys:
            nonoutlier_frame = fifo_frame[[fsr_key]]
            # A more aggresive filter for smoother signal recognition, 1/4 second smooth.
            nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()            
            fft_frame = convert_to_fft_signal(nonoutlier_frame)
            frame_agreement_score += score_frame_walk(fft_frame[[fsr_key]])
            seas_decom_prob_walk_by_fsr[fsr_key] = score_seasonal_decomposition(nonoutlier_frame[[fsr_key]])
       
        # Final Score for all.
        frame_score = probability_of_step(frame_agreement_score, seas_decom_prob_walk_by_fsr)
        data = [[frame_score]]
        row = pd.DataFrame(data, columns=['Activity-Walk'])
        
        if score_df is None:
            score_df = row
        else:
            score_df = score_df.append(row)
        
        end = time.time()
        print("The time of execution of above program is :", end-start)

    return score_df

def scan_stream_activity_walk_mean(mean_signal):
    number_of_rows = mean_signal.shape[0]
    fifo_length = 2000
    score_df = None
    count = 0
    
    for fifo_index in range(0, number_of_rows-fifo_length, 1):
        start = time.time()
        print('index: ' + str(fifo_index))
        fifo_frame = mean_signal.iloc[fifo_index:fifo_index+fifo_length]
        # filtered_fsr_keys = get_sanity_keys(fifo_frame.iloc[int(fifo_frame.shape[0]/2) + int(fifo_frame.shape[0]/4):], fsr_keys)
        filtered_fsr_keys = ['Mean-Walk']
        # fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
        seas_decom_prob_walk_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
        frame_agreement_score = 0
        frame_decompose_score = 0
        for fsr_key in filtered_fsr_keys:
            nonoutlier_frame = fifo_frame[[fsr_key]]
            # A more aggresive filter for smoother signal recognition, 1/4 second smooth.
            nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()            
            fft_frame = convert_to_fft_signal(nonoutlier_frame)
            frame_agreement_score += score_frame_walk(fft_frame[[fsr_key]])
            seas_decom_prob_walk_by_fsr[fsr_key] = score_seasonal_decomposition(nonoutlier_frame[[fsr_key]])
       
        # Final Score for all.
        frame_score = probability_of_step(frame_agreement_score, seas_decom_prob_walk_by_fsr)
        data = [[frame_score]]
        row = pd.DataFrame(data, columns=['Activity-Walk'])
        
        if score_df is None:
            score_df = row
        else:
            score_df = score_df.append(row)
        
        end = time.time()
        print("The time of execution of above program is :", end-start)

    return score_df

def probability_of_step(count_agreement, decompose_score_by_fsr):
    count_total = len(decompose_score_by_fsr)
    probability_fsr_agreement = 0.5
    probability_ARMA = 1 - probability_fsr_agreement

    # Compute Total Decompose Score
    decompose_total_percent = probability_ARMA * 100 # 0.5 * 100 = 50%
    decompose_percent_per_fsr = decompose_total_percent / count_total
    decompose_percent_sum = 0
    for value in decompose_score_by_fsr.values():
        decompose_percent_sum += decompose_percent_per_fsr * value

    return probability_fsr_agreement * (count_agreement / count_total) + decompose_percent_sum/100

def score_frame_walk(data_frame):
    is_step_validated = validate_complete_step(data_frame)
    if is_step_validated:
        return 1
    return 0

def validate_complete_step(data_frame):
    data_frame.columns = [column.replace("-", "_") for column in data_frame.columns]
    key = data_frame.columns[0]
    number_of_rows = data_frame.shape[0]
    left_hf = data_frame.iloc[:int(number_of_rows/2)]
    right_hf = data_frame.iloc[int(number_of_rows/2):]

    left_min_idx = (left_hf.idxmin())[0]
    left_max_idx = (left_hf.idxmax())[0]

    right_min_idx = (right_hf.idxmin())[0]
    right_max_idx = (right_hf.idxmax())[0]

    max_min_distance_limit = 50

    # print('zero' + str(left_min_idx) + '|' + str(left_max_idx) + '|' + str(right_min_idx) + '|' +  str(right_max_idx))
    if left_max_idx < left_min_idx and right_max_idx < right_min_idx:
        left_distance = left_min_idx - left_max_idx
        right_distance = right_min_idx - right_max_idx
        # print('first')
        if left_distance > max_min_distance_limit and right_distance > max_min_distance_limit:
            # Optional check-up
            left_diff_frame = data_frame.iloc[left_max_idx:left_min_idx].diff().dropna()
            right_diff_frame = data_frame.iloc[right_max_idx:right_min_idx].diff().dropna()
            mid_diff_frame = data_frame.iloc[left_min_idx:right_max_idx].diff().dropna()
            # Validate all values are decaying... if shape < m, a parameter for small deviation.
            # print('second')            
            if left_diff_frame.query(key + ' > 0').shape[0] == 0 and right_diff_frame.query(key + ' > 0').shape[0] == 0 and mid_diff_frame.query(key + ' < 0').shape[0] == 0:
                # print('third')
                # Verify edges as peaks and not just max
                is_left_max_peak = left_max_idx - data_frame.index[0] > 0
                is_right_min_peak = data_frame.index[-1] - right_min_idx > 0
                if is_left_max_peak and is_right_min_peak:
                    return True

    return False

def convert_to_fft_signal(data_frame):
    key = data_frame.columns[0]
    f = data_frame[key].astype(np.float32).to_numpy()
    # print(f)
    dt = 1/data_frame.shape[0] # 1/data_frame.shape[0]
    t = np.arange(0, 1, dt)

    n = len(t)
    fhat = np.fft.fft(f, n)
    PSD = fhat * np.conj(fhat) / n # Power Spectral Density
    freq = (1/(dt*n)) * np.arange(n)
    L = np.arange(1, np.floor(n/2), dtype='int')

    indices = PSD > 100
    PSDClean = PSD * indices
    fhat = indices * fhat
    ffilt = np.fft.ifft(fhat)
    result = pd.DataFrame(ffilt, columns=[key])
    result[key] = result[key].apply(lambda x: round(x.real))
    return result

#%% Compute Prediction Score for Idle Activity
# Pick idle state before anomaly happening.
offlineStream = pd.read_csv('./FreeFall-2liter.csv')
offlineStream = offlineStream[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6']].rolling(window=300).mean().dropna()
offlineStream.plot()
isIdlePrediction = scan_stream_idle(offlineStream)
isIdlePrediction = isIdlePrediction.reset_index()
#%%
isIdlePrediction['Activity-Idle'].plot()
plt.plot(isIdlePrediction.index, isIdlePrediction['Activity-Idle'], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Probability Idle')
plt.show()

# %% Execute Prediction for Walk Activities
# res = scan_stream_activity(offlineStream.iloc[20000:72000])
# res = scan_stream_activity(offlineStream.iloc[25000:30000])
# res = scan_stream_activity(offlineStream.iloc[38000:65000])
# res = scan_stream_activity_walk(offlineStream.iloc[20000:50000])
# avg_walk_v2 = avg_walk_v2.reset_index()
res = scan_stream_activity_walk_mean(avg_walk_v2)
res = res.reset_index()

#%% Present Prediction Score of Walk Activity
# plt.plot(offlineStream.iloc[4000:14000].index, offlineStream['fsr-3'].iloc[4000:14000], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.plot(res['Activity-Walk'].index, res['Activity-Walk'], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Walk Activity Prediction')
plt.show()
#%%
# buggy_step_detector_frame = res
# _step_detector_frame_20k_32k = res
# _step_detector_frame_30k_38k = res
_step_detector_frame_38k_63k = res
# %%
_step_detector_frame_38k_63k['Activity-Walk'].rolling(window=100).mean().dropna().plot()
# %%
offlineStream['fsr-1'].iloc[30199:32200].plot()
# %%
offlineStream[['fsr-1']].iloc[32249:34250]
# %%
temp = offlineStream['fsr-7']
plt.plot(temp.index, temp, 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('fsr-7')
plt.show()
# %%
result_mul = seasonal_decompose(offlineStream[['fsr-7']].rolling(window=1000).mean().dropna(), model='additive', freq=2000)
# %%
df_reconstructed = pd.concat([result_mul.seasonal, result_mul.trend, result_mul.resid, result_mul.observed], axis=1)
df_reconstructed.columns = ['seas', 'trend', 'resid', 'actual_values']
df_reconstructed.tail()
# %%
res.to_csv('./Activity-Walk_20k-50k.csv')
# %%

def score_seasonal_decomposition(data):
    column_key = data.columns[0]
    result_mul = seasonal_decompose(data, model='multiplicative', freq=500)
    # Actual Values = Product of (Seasonal * Trend * Resid)
    df_reconstructed = pd.concat([result_mul.seasonal, result_mul.trend, result_mul.resid, result_mul.observed], axis=1)
    df_reconstructed.columns = ['seas', 'trend', 'resid', 'actual_values']
    df_reconstructed = df_reconstructed.dropna()

    return float(is_walk_residual_multiplicative(df_reconstructed['resid'])) * 0.5 + float(is_walk_trend_multiplicative(df_reconstructed[['trend']])) * 0.5
    
def is_walk_residual_multiplicative(data_resid):
    number_of_rows = data_resid.shape[0]
    window_length = 10
    for i in range(0, number_of_rows-window_length, 10):
        fifo_frame = data_resid.iloc[i:i+window_length]
        frame_min = fifo_frame.min()
        frame_max = fifo_frame.max()
        frame_mean = fifo_frame.mean()
        if not(frame_mean < 1.01 and frame_mean >= 0.98 and frame_min > 0.98 and frame_max < 1.05):
            return False
    return True

def is_walk_trend_multiplicative(data_trend):
    key = data_trend.columns[0]
    frame_min_index = (data_trend.idxmin())[0]
    frame_max_index = (data_trend.idxmax())[0]
    is_left_min_peak = frame_max_index - data_trend.index[0] > 0
    is_right_max_peak = data_trend.index[-1] - frame_min_index > 0

    if frame_min_index < frame_max_index and is_left_min_peak and is_right_max_peak:
        left_diff_frame = data_trend.iloc[0:frame_min_index].diff().apply(lambda x: round(x)).dropna()
        right_diff_frame = data_trend.iloc[frame_max_index:data_trend.index[-1]].diff().apply(lambda x: round(x)).dropna()
        mid_diff_frame = data_trend.iloc[frame_min_index:frame_max_index].diff().apply(lambda x: round(x)).dropna()

        if left_diff_frame.query(key + ' > 0').shape[0] == 0 and right_diff_frame.query(key + ' > 0').shape[0] == 0 and mid_diff_frame.query(key + ' < 0').shape[0] == 0:
            return True
    return False

#%% Observe on FFT signal!
temp = offlineStream[['fsr-3']].iloc[25200:27200].rolling(window=200).mean().dropna()
temp = convert_to_fft_signal(temp)
plt.plot(temp.index, temp, 'r-', lw=2, alpha=0.6, label='.' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('fsr-3-fft-ifft')
plt.show()
# score_seasonal_decomposition(temp)

# %%
float(True)
# %%
offlineStream['fsr-1'].rolling(window=200).mean().dropna().pct_change(periods=200).plot()
# %%
x = np.arange(0, 1, 0.001)
y = expon.cdf(x, 0, 0.009)
y = 1-y
epsilon = 0.01
plt.plot(x, y)
# %%
plt.plot(x, y, 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Percent-Change')
plt.ylabel('Probability Idle')
plt.show()
# %%
from scipy.stats import mode

# temp = isIdlePrediction['Activity-Idle']#.rolling(window=600).apply(lambda x: mode(x)[0])
temp = offlineStream['fsr-1']
# temp.plot()
plt.plot(temp.index, temp, 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestemp')
plt.ylabel('FreeFall-Book.csv : fsr-1')
plt.show()
# %%
