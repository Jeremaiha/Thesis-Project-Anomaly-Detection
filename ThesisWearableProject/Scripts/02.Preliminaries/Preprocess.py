#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
#
# Load AutoReg class from statsmodels.tsa.ar_model module
#
from statsmodels.tsa.ar_model import AutoReg
# Load and plot the time-series data
#
url='https://raw.githubusercontent.com/jenfly/opsd/master/opsd_germany_daily.csv'
df = pd.read_csv(url,sep=",")
df['Consumption'].plot()

#%% Load Data
walk_frames = pd.read_csv('./Walk/04_Office_Walk.csv')
# walk_frames = walk_frames.iloc[50000:60000]
walk_frames['fsr-1'].plot()
# Check for stationarity of the time-series data
# We will look for p-value. In case, p-value is less than 0.05, the time series
# data can said to have stationarity

#%%
from statsmodels.tsa.stattools import adfuller
#
# Run the test
#
df_stationarityTest = adfuller(df['Consumption'], autolag='AIC')
#
# Check the value of p-value
#
print("P-value: ", df_stationarityTest[1])
#
# Next step is to find the order of AR model to be trained
# for this, we will plot partial autocorrelation plot to assess
# the direct effect of past data on future data

#%% 
#
# Run the test
#
# df_stationarityTest = adfuller(walk_frames['piezo'], autolag='AIC')
df_stationarityTest = adfuller(walk_frames['fsr-1'], autolag='AIC')
#
# Check the value of p-value
#
print("P-value: ", df_stationarityTest[1])

#%%
from statsmodels.graphics.tsaplots import plot_pacf
pacf = plot_pacf(df['Consumption'], lags=25)

#
# Create training and test data
#
train_data = df['Consumption'][:len(df)-100]
test_data = df['Consumption'][len(df)-100:]
#
# Instantiate and fit the AR model with training data
#
ar_model = AutoReg(train_data, lags=8).fit()
#
# Print Summary
#
print(ar_model.summary())

#%%
pacf = plot_pacf(walk_frames['fsr-2'], lags=2000)

#
# Create training and test data
#
walk_len = 10000
train_data = walk_frames['fsr-2'][20000:60000]
test_data = walk_frames['fsr-2'][10000:20000]
#
# Instantiate and fit the AR model with training data
#
#%%
ar_model = AutoReg(train_data, lags=2000).fit()
#
# Print Summary
#
print(ar_model.summary())

#
# Make the predictions
#%%
pred = ar_model.predict(start=len(train_data), end=(len(df)-1), dynamic=False)
#
# Plot the prediction vs test data
#
from matplotlib import pyplot
pyplot.plot(pred)
pyplot.plot(test_data, color='red')


# %%
