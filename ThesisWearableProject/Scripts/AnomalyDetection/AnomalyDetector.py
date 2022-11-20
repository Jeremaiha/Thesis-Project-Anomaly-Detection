# Creating a moving window with all described features.
# Check about ROC curve.

#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats
import math
from scipy.stats import expon
import time


#%% Read Offline Data..
# offlineStream = pd.read_csv('./05_Travel.csv')
offlineStream = pd.read_csv('./01_Walk_Home.csv')
# offlineStream = pd.read_csv('./FreeFall-Olives.csv')
# offlineStream = pd.read_csv('./FreeFall-Olives.csv')
offlineStream = offlineStream[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5']].rolling(window=300).mean().dropna()
offlineStream['fsr-x'] = offlineStream.mean(axis=1)
offlineStream.plot()
# offlineStream['fsr-5'].iloc[4000:14000].plot()
# result = scan_stream_outliers(offlineStream['fsr-3'].iloc[0:2000])
# result = result.reset_index()
# result = result.drop('index', axis=1)
# result['fsr-3'].plot()

#%% Helpers
def is_fsr_key(key):
    return str.__contains__(key, 'fsr')

def convert_to_voltage(data_frame, resistance):
    input_voltage = 3.3
    teensy_res_bit = math.pow(2, 12)
    voltage_frame = data_frame.copy()
    
    voltage_frame = voltage_frame.apply(lambda x: (x * (input_voltage/teensy_res_bit)/resistance))
    return voltage_frame

def grubbs_stat(y):
    std_dev = np.std(y)
    avg_y = np.mean(y)
    abs_val_minus_avg = abs(y - avg_y)
    max_of_deviations = max(abs_val_minus_avg)
    max_ind = np.argmax(abs_val_minus_avg)
    Gcal = max_of_deviations/ std_dev
    # print("Grubbs Statistics Value : {}".format(Gcal))
    return Gcal, max_ind

def calculate_critical_value(size, alpha):
    t_dist = stats.t.ppf(1 - alpha / (2 * size), size - 2)
    numerator = (size - 1) * np.sqrt(np.square(t_dist))
    denominator = np.sqrt(size) * np.sqrt(size - 2 + np.square(t_dist))
    critical_value = numerator / denominator
    # print("Grubbs Critical Value: {}".format(critical_value))
    return critical_value

def check_G_values(Gs, Gc, inp, max_index):
    if Gs > Gc:
        # print('{} is an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
        return True
    else:
        # print('{} is not an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
        return False

def ESD_Test(input_series, alpha, max_outliers):
    index_set = set()
    for iterations in range(max_outliers):
        Gcritical = calculate_critical_value(len(input_series), alpha)
        Gstat, max_index = grubbs_stat(input_series)
        should_remove = check_G_values(Gstat, Gcritical, input_series, max_index)
        # print('check - ')
        if should_remove:
            index_set.add(max_index)            
            # print('Removed.')
    
    return index_set

#%% Scan.. 
def scan_stream_outliers(data_frame):
    # return data_frame
    nonOutlier_data = data_frame.copy()
    number_of_rows = data_frame.shape[0]
    inner_window_length = int(number_of_rows/10)#int(number_of_rows/200)
    count_outliers = 0
    outlier_scalar = 2
    index_set = set()

    for i in range(0, number_of_rows-inner_window_length-count_outliers, 5):
        window_arr = nonOutlier_data.iloc[i:i+inner_window_length-1].to_numpy()
        window_mean = np.mean(window_arr)
        window_std = np.std(window_arr, ddof=1)
        if i+inner_window_length >= number_of_rows-inner_window_length-count_outliers:
            # print('Ended scanning.')
            break
        last_window_val = nonOutlier_data.iloc[i+inner_window_length]
        outlier_upper_bound = window_mean + outlier_scalar * window_std
        outlier_lower_bound = window_mean - outlier_scalar * window_std
        if last_window_val > outlier_upper_bound or last_window_val < outlier_lower_bound: # Outlier
            # index_set.add(i+inner_window_length)
            nonOutlier_data = nonOutlier_data.drop([nonOutlier_data.index[i+inner_window_length]])
            count_outliers += 1
            # print('did remove at index ' + str(i+inner_window_length))

    return nonOutlier_data

def scan_grubb_outliers(data_frame):
    # return data_frame
    number_of_rows = data_frame.shape[0]
    inner_window_length = 15# int(number_of_row-1)
    index_set = set()
    count_outliers = 0
    nonOutlier_data = data_frame.copy()
    # Find all grubs outliers.
    for i in range(0, number_of_rows-inner_window_length, inner_window_length):
        if i+inner_window_length >= number_of_rows-inner_window_length-count_outliers:
            # print('Ended scanning.')
            break
        outlier_indexes = ESD_Test(data_frame.iloc[i:i+inner_window_length], 0.05, 1)
        shifted_outlier_indexes = set()
        for index in outlier_indexes:
            newValue = index + i
            shifted_outlier_indexes.add(newValue)
        index_set.update(shifted_outlier_indexes)
        # print('index: ' + str(i))
        # 
        count_outliers = len(index_set)
    
    for index in index_set:
        nonOutlier_data.iloc[index] = math.nan
        # print('did remove grubbs outlier.')

    nonOutlier_data = nonOutlier_data.dropna()

    return nonOutlier_data

def scan_stream(data_frame):
    number_of_rows = data_frame.shape[0]
    fifo_length = 1000
    cumulative_score_df = None
    count = 0
    fsr_resistance = 800 # 800k Ohm
    all_keys = list(data_frame.columns)
    fsr_keys = list(filter(is_fsr_key, all_keys))
    
    for fifo_index in range(0, number_of_rows-fifo_length, 10):
        start = time.time()
        print('index: ' + str(fifo_index))
        fifo_frame = data_frame.iloc[fifo_index:fifo_index+fifo_length]

        filtered_fsr_keys = get_sanity_keys(fifo_frame, fsr_keys)
        fsr_keys = filtered_fsr_keys # Optimization: Don't check deleted keys again.
        prob_hit_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
        
        for fsr_key in filtered_fsr_keys:
            nonoutlier_frame = convert_to_voltage(fifo_frame[fsr_key], fsr_resistance)
            nonoutlier_frame = scan_stream_outliers(nonoutlier_frame)
            nonoutlier_frame = scan_grubb_outliers(nonoutlier_frame)
            nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()
            frame_score = score_frame(nonoutlier_frame)
            prob_hit_by_fsr[fsr_key] = frame_score
        

        # Final Score for all.
        ordered_prob_hit_by_fsr = {key: val for key, val in sorted(prob_hit_by_fsr.items(), key = lambda ele: ele[1], reverse=True)}
        final_score = score_fsrs(ordered_prob_hit_by_fsr)
        data = [[final_score]]
        row = pd.DataFrame(data, columns=['cumulative_hit_score'])
        
        if cumulative_score_df is None:
            cumulative_score_df = row
        else:
            cumulative_score_df = cumulative_score_df.append(row)
        
        end = time.time()
        print("The time of execution of above program is :", end-start)
        #
        # print('fifo index: ' + str(fifo_index))
        # fsr_key = 'fsr-5'

        # nonoutlier_frame = convert_to_voltage(fifo_frame[fsr_key], fsr_resistance)
        # nonoutlier_frame = scan_stream_outliers(nonoutlier_frame)
        # nonoutlier_frame = scan_grubb_outliers(nonoutlier_frame)
        # nonoutlier_frame = nonoutlier_frame.rolling(window=200).mean().dropna()
        # frame_score = score_frame(nonoutlier_frame)
        # end = time.time()
        # print("The time of execution of above program is :", end-start)
        # data = [[frame_score]]
        # row = pd.DataFrame(data, columns=['hit_score'])
        
        # if df is None:
        #     df = row
        # else:
        #     df = df.append(row)
        

    return cumulative_score_df
    # return nonoutlier_frame

def score_frame(data_frame):
    x = np.arange(0, 1, 0.0001)
    y = expon.cdf(x, 0, 0.3)
    epsilon = 0.01
    inner_window_frame = 10
    pct_df = data_frame.pct_change(periods=200).dropna()
    number_of_rows = pct_df.shape[0]
    min_tuple = [0, 0]

    for index in range(0, number_of_rows-inner_window_frame, inner_window_frame):
        subframe = pct_df.iloc[index:index+inner_window_frame]
        subframe_min = abs(subframe.min())
        result = np.where(np.logical_and(x >= subframe_min-epsilon, x <= subframe_min+epsilon))
        if len(result[0])==0:
            continue
        distribution_index = result[0][0]

        if min_tuple[0] < subframe_min:
            min_tuple[0] = subframe_min
            min_tuple[1] = y[distribution_index]

        # print(y[distribution_index])
    
    return min_tuple[1]
        # subframe.max()


#%% Execute and Test
result_hit_prediction = scan_stream(offlineStream[['fsr-x']])
result_hit_prediction = result_hit_prediction.reset_index()

#%%
# result_hit_prediction['cumulative_hit_score'].plot()
plt.plot(result_hit_prediction.index, result_hit_prediction['cumulative_hit_score'], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Anomaly Prediction Score')
plt.show()
# %%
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

def is_signal_saturated(data):
    number_of_rows = data.shape[0]
    window = 100
    
    for index in range(0, number_of_rows-window, 1):
        subframe = data.iloc[index : index+window]
        mean = subframe.mean()
        if mean < 10:
            return True
    return False

def get_sanity_keys(data, keys):
    result = keys.copy()

    for key in keys:
        # start = time.time()
        isNoise = is_signal_noise(data[key]) or is_signal_saturated(data[key])
        # end = time.time()
        # print("The time of execution of above program is :", end-start)

        if isNoise:
            result.remove(key)

    return result

#%%
fsr_key = 'fsr-1'
temp = offlineStream[fsr_key].iloc[0:1000]
start = time.time()
print(is_signal_saturated(temp))
end = time.time()
print("The time of execution of above program is :", end-start)
# temp.plot()

# %%
fsr_key = 'fsr-11'
temp = offlineStream[fsr_key].iloc[0:8000]
temp = scan_stream_outliers(temp)
temp = scan_grubb_outliers(temp)
temp = temp.rolling(window=200).mean().dropna()
# temp = temp.pct_change(periods=200).dropna()
# offlineStream['fsr-11'].plot()
# %%
temp = temp.reset_index()
temp = temp.drop('index', axis=1)
temp.plot()
# %%
temp.pct_change(periods=200).plot()
# temp = temp[fsr_key].pct_change(periods=200)
#%%
temp = temp.assign(PureValue = lambda x: ((x['fsr-11']*(3.3/4096))/800))
temp['PureValue'].pct_change(periods=200).plot()
# %%
result = score_frame(temp)
# %%
temp.dropna().shape[0]

# %%
data = [[4]]
row = pd.DataFrame(data, columns=['hit_score'])
df = row
# %%
df = df.append(row)
# %%
# result = result.reset_index()
result.plot()
# %%
result = result.drop('index', axis=1)

# %%
plt.plot(offlineStream.iloc[5700:9000].index, offlineStream['fsr-5'].iloc[5700:9000], 'r-', lw=2, alpha=0.6, label='Leg Kick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('fsr[5]:Raw-Value')
plt.show()
# %%
plt.plot(result_2.index, result_2['hit_score'], 'r-', lw=2, alpha=0.6, label='Leg Kick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Probability of Hit')
plt.show()
# %%

start = time.time()
convert_to_voltage(temp, 800)
end = time.time()
print("The time of execution of above program is :", end-start)

# %%
temp.plot()
# %%
# result_2 = result_2.reset_index()
# result_2 = result_2.drop('index', axis=1)
result_2['hit_score'].plot()
# %%
start = time.time()
grubb_df = scan_grubb_outliers(offlineStream['fsr-5'].iloc[0:1000])
end = time.time()
print("The time of execution of above program is :", end-start)
# %%
grubb_df.plot()

# %%
start = time.time()
nonoutlier_frame = offlineStream['fsr-5'].iloc[1000:2000].rolling(window=200).mean().dropna()
end = time.time()
print("The time of execution of above program is :", end-start)
# %%
start = time.time()
nonoutlier_frame = scan_stream_outliers(offlineStream['fsr-5'].iloc[1000:2000])
end = time.time()
print("The time of execution of above program is :", end-start)

# %%
start = time.time()
nonoutlier_frame = score_frame(nonoutlier_frame)
end = time.time()
print("The time of execution of above program is :", end-start)


# %%
pct_df = nonoutlier_frame.pct_change(periods=200).dropna()
# %%
all_keys = list(offlineStream.columns)
fsr_keys = list(filter(is_fsr_key, all_keys))
filtered_fsr_keys = get_sanity_keys(offlineStream, fsr_keys)
prob_hit_by_fsr = dict(zip(filtered_fsr_keys, zip(len(filtered_fsr_keys) * [0])))
# %%
prob_hit_by_fsr['fsr-12'] = 0.13242
# %%
prob_hit_by_fsr.values
# %%
res = {key: val for key, val in sorted(prob_hit_by_fsr.items(), key = lambda ele: ele[1], reverse=True)}

# %%
print(list(res.keys()))
# %%
new_filt = dict(filter(lambda val: val[1] > 0.2, res.items()))
# %% Let's generate an arbitrary formula to satisfy a hit prediction.
def score_fsrs(fsrs_dict):
    ordered_keys = fsrs_dict.keys()
    splits_count = len(ordered_keys)

    if splits_count == 0:
        return 0
    elif splits_count == 1:
        key = list(fsrs_dict.keys())[0]
        return fsrs_dict[key]
    elif splits_count == 2:
        keys = list(fsrs_dict.keys())
        return 0.5*fsrs_dict[keys[0]] + 0.5*fsrs_dict[keys[1]]
    # More than 2 fsrs are active..
    probability_factor = []
    factor = 100
    for i in range(0, splits_count):
        factor /= 2
        probability_factor.append(factor)
    probability_carry = (100-sum(probability_factor))/splits_count
    probability_factor = list(map(lambda x: x + probability_carry, probability_factor))

    factors_index = 0
    result_sum = 0
    for key in ordered_keys:
        result_sum += fsrs_dict[key] * probability_factor[factors_index]
        factors_index += 1
    print(result_sum)
    return result_sum
score_fsrs(res)
# %%
result_3['cumulative_hit_score'] = result_3['cumulative_hit_score'].apply(lambda x: x/100)
#%%
# result_3['cumulative_hit_score'].plot()
plt.plot(result_3['cumulative_hit_score'].index, result_3['cumulative_hit_score'], 'r-', lw=2, alpha=0.6, label='01_Walk_Home' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Predict Hit (valid fsrs)')
plt.show()

# %%
result.plot()
# %%
result_hit_prediction = result_hit_prediction.reset_index()
result_hit_prediction['cumulative_hit_score'].plot()
# %%
# result_hit_prediction['cumulative_hit_score'] = result_hit_prediction['cumulative_hit_score'].apply(lambda x: x/100)
plt.plot(result_hit_prediction['cumulative_hit_score'].index, result_hit_prediction['cumulative_hit_score'], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('Predict Hit (valid fsrs)')
plt.show()
# %%
plt.plot(offlineStream.iloc[4000:14000].index, offlineStream['fsr-3'].iloc[4000:14000], 'r-', lw=2, alpha=0.6, label='LegKick' , color = 'k')
plt.xlabel('Timestamp')
plt.ylabel('FSR-3 Raw Value')
plt.show()

# %%
x = np.arange(0, 100, 0.01)
y = expon.cdf(x, 0, 20)
plt.plot(x, 1-y)
# %%
dist_greatest = 5.004
min_frame_score = -1
epsilon = 1
if dist_greatest >= 100:
    min_frame_score = 0
result = np.where(np.logical_and(x >= dist_greatest-epsilon, x <= dist_greatest+epsilon))
if len(result[0])!=0:
    distribution_index = result[0][0]
    min_frame_score = y[distribution_index]
print(min_frame_score)
# %%
