#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import scipy.stats as stats


#%%
# df = pd.read_csv('./FreeFall-Book.csv')
# df = pd.read_csv('./FreeFall-2liter.csv')
# df = pd.read_csv('./LegKick.csv')
# df = pd.read_csv('./SmallBallThrow.csv')
# df = pd.read_csv('./AvgBallStrongThrow.csv')
# df = pd.read_csv('./FreeFall-Olives.csv')
# df = pd.read_csv('./FreeFall-cola300ml.csv')
# df = pd.read_csv('./FreeThrow-Wallet.csv')
# df = pd.read_csv('./Home_Walk.csv')
# df = pd.read_csv('./01_Walk_Home.csv')#.iloc[:].rolling(window=50).mean().dropna()
df = pd.read_csv('./05_Travel.csv')
key = 'fsr-1'
df[key].plot()

#%%                                             
def plot_graph(data, key):
# df['fsr-12'].plot()
    smoothen_data = data[key].iloc[:].rolling(window=200).mean().dropna()
    # smoothen_data = df[key].iloc[13600:13700].rolling(window=50).mean().dropna()
    # smoothen_data.plot()
    # dy1dx = smoothen_data.calc.derivative()
    dy1dx = smoothen_data.pct_change(periods=200)
    # dy1dx = smoothen_data.pct_change(periods=1).plot()
    # dy1dx.iloc[:].rolling(window=200).mean().dropna().plot()
    dy1dx.plot()

    # gradients = np.gradient(smoothen_data.to_numpy(), 1)
    # plt.plot(gradients)

plot_graph(df, key)

def plot_outliers(frame):
    number_of_rows = data_frame.shape[0]
    for i in range(0, number_of_rows-inner_window_length-count_outliers, 1):

    frame = frame.reset_index()
    outlier_index = ESD_Test(frame[key], 0.05, 1)
    # print()
    outlier_index += start
    data[key].iloc[outlier_index-50:outlier_index+50].plot()

# plot_outliers(df, 'fsr-4')
#%%
def scan_stream_outliers(data_frame):
    nonOutlier_data = data_frame.copy()
    inner_window_length = 10
    number_of_rows = data_frame.shape[0]
    count_outliers = 0
    outlier_scalar = 2

    for i in range(0, number_of_rows-inner_window_length-count_outliers, 1):
        window_arr = nonOutlier_data.iloc[i:i+inner_window_length-1].to_numpy()
        window_mean = np.mean(window_arr)
        window_std = np.std(window_arr, ddof=1)
        if i+inner_window_length >= number_of_rows-inner_window_length-count_outliers:
            print('Ended scanning.')
            break
        last_window_val = nonOutlier_data.iloc[i+inner_window_length]
        outlier_upper_bound = window_mean + outlier_scalar * window_std
        outlier_lower_bound = window_mean - outlier_scalar * window_std
        if last_window_val > outlier_upper_bound or last_window_val < outlier_lower_bound: # Outlier
            nonOutlier_data = nonOutlier_data.drop([nonOutlier_data.index[i+inner_window_length]])
            count_outliers += 1
            print('did remove at index ' + str(i+inner_window_length))

    return nonOutlier_data

smoothed_data = df.rolling(window=50).mean().dropna()['fsr-3']
smoothed_data.plot()
#%%
result = scan_stream_outliers(smoothed_data)
result = result.reset_index()
result['fsr-3'].plot()
#%%
window_arr = smoothed_data.iloc[0:2000].to_numpy()
window_mean = np.mean(window_arr)
print(window_mean)
#%%
print(smoothed_data.shape[0] - result.shape[0])
#%%
df.rolling(window=50).mean().dropna()['fsr-3'].plot()
#%%
#%%
def grubbs_stat(y):
    std_dev = np.std(y)
    avg_y = np.mean(y)
    abs_val_minus_avg = abs(y - avg_y)
    max_of_deviations = max(abs_val_minus_avg)
    max_ind = np.argmax(abs_val_minus_avg)
    Gcal = max_of_deviations/ std_dev
    print("Grubbs Statistics Value : {}".format(Gcal))
    return Gcal, max_ind

def calculate_critical_value(size, alpha):
    t_dist = stats.t.ppf(1 - alpha / (2 * size), size - 2)
    numerator = (size - 1) * np.sqrt(np.square(t_dist))
    denominator = np.sqrt(size) * np.sqrt(size - 2 + np.square(t_dist))
    critical_value = numerator / denominator
    print("Grubbs Critical Value: {}".format(critical_value))
    return critical_value

def check_G_values(Gs, Gc, inp, max_index):
    if Gs > Gc:
        print('{} is an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
    else:
        print('{} is not an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))

def ESD_Test(input_series, alpha, max_outliers):
    result_data = input_series.to_numpy()
    for iterations in range(max_outliers):
        Gcritical = calculate_critical_value(len(input_series), alpha)
        Gstat, max_index = grubbs_stat(input_series)
        check_G_values(Gstat, Gcritical, input_series, max_index)
        print('check - ')
        result_data = np.delete(result_data, max_index)
        print('check - ')
        return max_index
#%%
# df['fsr-3'].iloc[6850:8400].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[5550:6800].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[5150:5700].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[6800:7050].rolling(window=50).mean().dropna().plot()
# df['fsr[3]'].iloc[56000:57600].rolling(window=50).mean().dropna().plot()
# df['fsr[3]'].iloc[44600:45000].plot()
# %%
for index in range(2,7):
    indexKey = 'fsr-'  + str(index)
    plot_graph(indexKey)
# %%

from pandas.testing import assert_series_equal
import pandas_helper_calc
# %%
dy1dx = df["fsr-3"].calc.derivative()
dy1dx.plot()
# %%
#Importing required modules
import seaborn as sb
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import expon
 
#Applying the expon class methods
x = np.linspace(0.00001,10, 10000)

pdf = 1-expon.pdf(x)
 
#Visualizing the results
sb.set_style('whitegrid')
plt.plot(x, pdf , 'r-', lw=2, alpha=0.6, label='expon pdf' , color = 'k')
plt.xlabel('intervals')
plt.ylabel('Probability Density')
plt.show()
# %%
x = expon.rvs(scale=4, size=1000)
pdf = 1-expon.pdf(x)
sb.set_style('whitegrid')
plt.plot(x, pdf , 'r-', lw=2, alpha=0.6, label='expon pdf' , color = 'k')
plt.xlabel('intervals')
plt.ylabel('Probability Density')
plt.show()
# plt.hist(x, density=True, edgecolor='black')
# %%
from scipy.optimize import curve_fit

def exp_func(x, a, b, c):
    return a * np.exp(-b * x) + c

eta = np.array([1,0.5,0.3,0.25, 0])
cdf = np.array([1e-9,9.9981e-10,9.9504e-10,9.7905e-10,9.492e-10])
popt, pcov = curve_fit(exp_func, eta, cdf)
plt.plot(eta, cdf)
plt.plot(eta, exp_func(eta, *popt), 'r-', label='fit: a=%5.3f, b=%5.3f, c=%5.3f' % tuple(popt))
plt.legend()
plt.show()
# %%
x = np.arange(0, 1, 0.0001)
y = expon.cdf(x, 0, 0.3)

plt.plot(x, y, 'r-', lw=2, alpha=0.6, label='expon pdf' , color = 'k')
plt.xlabel('PCT(periods=200)')
plt.ylabel('Probability Density')
plt.show()
# %%
num = 0.0
epsilon = 0.01
while num < 1:
    num += 0.00001
    # print(num)
    # index = np.where(rounded_x == num)[0][0]
    result = np.where(np.logical_and(x >= num-epsilon, x <= num+epsilon))
    index = result[0][0]
    # print(index)
    print(y[index])
# %%
def round_value(value):
    return round(value, 2)
rounded_x = np.array(list(map(round_value, x)))
# for val in rounded_x:
    # np.where(roun == val)[0][0]
# %%
# np.where(rounded_x == 1)[0][0]
value = 0.623
epsilon = 0.01
result = np.where(np.logical_and(rounded_x >= value-epsilon, rounded_x <= value+epsilon))
index = result[0][0]
y[index]
# len(result)
# %%
def binary_search(value, x_arr, y_arr):
    arr_len = len(arr)

    if value > 1:
        return -1

    while (arr_len >= 2):
        arr_len /= 2
        split_value = arr[int(arr_len)]
        if value == split_value:
            return y_arr[int(arr_len)]
        if value < arr_len:

