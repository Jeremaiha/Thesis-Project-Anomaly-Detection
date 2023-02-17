#%% ----------- Quantitative Time Series Data ----------------
import numpy as np
from statsmodels.tsa.stattools import adfuller
# Define the hypothesis
null_hypothesis = "The time-series data is stationary."

# Collect time-series data
import pandas as pd

# df = pd.read_csv("v2-rest.csv")
# df = pd.read_csv("04_Office_Walk.csv")
# df = pd.read_csv("walk-slow-clearSurface-noSteep.csv")
# df = pd.read_csv("sets-of-stairs-average-climb.csv")
# df = pd.read_csv("FreeFall-2liter.csv")
df = pd.read_csv("FreeFall-Book.csv")
# df = df.loc[53000:59400]
# df = df.loc[60000:]
# df = df.loc[2000:30000]
df = df.loc[10000:24000]
# df = df.loc[46000:61400]
# x = df["accelerometer[0]"].rolling(window=100).mean().dropna()
x = df["fsr-3"].rolling(window=500).mean().dropna()
x.plot()

#%%
# Determine the appropriate statistical test

adf_statistic, p_value, _, _, _, _ = adfuller(x)

# Set the significance level
alpha = 0.05

# Make a decision about the null hypothesis
if p_value < alpha:
    print("Reject the null hypothesis.")
else:
    print("Fail to reject the null hypothesis.")

# %% Verify with more serious time series hypotheses test

# Perform the ADF test
result = adfuller(x)

print("ADF Statistic:", result[0])
print("p-value:", result[1])
print("Critical Values:")
for key, value in result[4].items():
    print(f'   {key}: {value}')

# %%
from statsmodels.tsa.statespace.structural import UnobservedComponents
from statsmodels.tsa.statespace.tools import diff

# Create an instance of the state space model
model = UnobservedComponents(x, 'llevel')

# Fit the model to the data
res = model.fit()

# Print the model results
print(res.summary())

#%% Perform the KPSS test
from statsmodels.tsa.stattools import kpss

result = kpss(x)

print("KPSS Statistic:", result[0])
print("p-value:", result[1])
print("Critical Values:")
for key, value in result[3].items():
    print(f'   {key}: {value}')

# %%
from statsmodels.tsa.stattools import adfuller

# Perform the ADF test with a constant and trend
result = adfuller(x,regression='c')

print("ADF Statistic:", result[0])
print("p-value:", result[1])
print("Critical Values:")
for key, value in result[4].items():
    print(f'   {key}: {value}')
# %%
from statsmodels.tsa.stattools import zivot_andrews

# Perform the ZA test
result = zivot_andrews(x)

print("ZA Statistic:", result[0])
print("p-value:", result[1])
print("Critical Values:")
for key, value in result[2].items():
    print(f'   {key}: {value}')

# %%
from statsmodels.stats.diagnostic import acorr_ljungbox

# Perform the Ljung-Box test
result = acorr_ljungbox(x, lags=2000, return_df=False)

print("Ljung-Box Statistic:", result[0][0])
print("p-value:", result[1][0])

# %%
# Perform the ADF test with a specific number of lags
def evaluate_hypothesis(input):
    result = adfuller(input, maxlag=1000, regression='c')

    print("ADF Statistic:", result[0])
    print("p-value:", result[1])
    print("Critical Values:")
    for key, value in result[4].items():
        print(f'   {key}: {value}')
 
# %% Clear-up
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
            # print('Ended scanning.')
            break
        last_window_val = nonOutlier_data.iloc[i+inner_window_length]
        outlier_upper_bound = window_mean + outlier_scalar * window_std
        outlier_lower_bound = window_mean - outlier_scalar * window_std
        if last_window_val > outlier_upper_bound or last_window_val < outlier_lower_bound: # Outlier
            nonOutlier_data = nonOutlier_data.drop([nonOutlier_data.index[i+inner_window_length]])
            count_outliers += 1
            # print('did remove at index ' + str(i+inner_window_length))
    
    print('Total Removed - ' + str(count_outliers))
    return nonOutlier_data

 # %%

try:
    start_index = 0
    end_index = 12000
    stride = 6000
    while True:   
        sub_frame = x.iloc[start_index:end_index]
        cleaned_outliers = scan_stream_outliers(sub_frame)
        evaluate_hypothesis(cleaned_outliers)
        cleaned_outliers.plot()
        print('from - to : ' + str(start_index) + str(end_index))
        start_index += stride
        end_index += stride

except:
    print('finished')


# %%
x.shape[0]
# %%
