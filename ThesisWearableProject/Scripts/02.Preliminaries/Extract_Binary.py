## This document contains the formal execution for shooting experiment over fabric V2.
#   
#   Xmetix.ltd
#%% Imports

from struct import unpack
import os
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library
import warnings
warnings.filterwarnings('ignore')
sns.set(style='whitegrid', palette='muted', font_scale=1.2)

#%% Load methods
def plotPiezoAccelerometersSensors(df, filename):
    temp_df = df.copy()
    temp_df = temp_df.rename(columns={"accelerometer[0]":"acc-X", "accelerometer[1]":"acc-Y", "accelerometer[2]":"acc-Z"})
    fig,ax =  plt.subplots( 2, 2,
                        figsize = ( 10, 8))

    X_label = 'Seconds'

    sns.lineplot( x = X_label, y = "piezo", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "acc-X", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "acc-Y", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "acc-Z", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def plot_sensors(df, filename):
    temp_df = df.copy()
    # temp_df = temp_df.rename(columns={"fsr[1]":"fsr-1", "fsr[3]":"fsr-2", "fsr[8]":"fsr-3", "fsr[9]":"fsr-4"})

    X_label = 'Seconds'

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr[0]", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr[1]", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr[2]", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "fsr[3]", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr[8]", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr[9]", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr[10]", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "fsr[12]", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def plot_fabric4(df, filename):
    temp_df = df.copy()
    temp_df = temp_df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4"})

    X_label = 'Seconds'

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr-1", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr-2", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr-3", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "fsr-4", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def plot_fabric3(df, filename):
    temp_df = df.copy()
    temp_df = temp_df.rename(columns={"fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7"})

    X_label = 'Seconds'
    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = "fsr-5", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "fsr-6", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "fsr-7", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def getDictionaryFromData(binaryObject):
    frame = {
        'piezo': [binaryObject[0]],
        'accelerometer[0]': [binaryObject[1]],
        'accelerometer[1]': [binaryObject[2]],
        'accelerometer[2]': [binaryObject[3]],
        'fsr[0]': [binaryObject[4]],
        'fsr[1]': [binaryObject[5]],
        'fsr[2]': [binaryObject[6]],
        'fsr[3]': [binaryObject[7]],
        # 'fsr[4]': [binaryObject[8]],
        # 'fsr[5]': [binaryObject[9]],
        # 'fsr[6]': binaryObject[10],
        # 'fsr[7]': binaryObject[11],
        'fsr[8]': [binaryObject[12]],
        'fsr[9]': [binaryObject[13]],
        'fsr[10]': [binaryObject[14]],
        # 'fsr[11]': [binaryObject[15]],
        'fsr[12]': [binaryObject[16]],
        # 'fsr[13]': [binaryObject[17]],
        # 'fsr[14]': [binaryObject[18]],
        # 'fsr[15]': [binaryObject[19]],           
        'T-Sec': [binaryObject[20]],
        # 'T-Milli': [binaryObject[21]],
        'T-Micro': [binaryObject[22]],
    }
    return frame

def preprocessTimestamp(df):
    tempMicroDF = df[['T-Micro', 'T-Sec']]
    MaxStampsInSecond = 10000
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

    df = df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4","fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7", "fsr[12]":"fsr-8"})

    return df

#%% Reload Data
HEADER_SIZE = 52
filename = 'Binary_REC_standby.BIN'
print(filename)
recordDF = None
CountFileObjects = os.path.getsize(filename) / HEADER_SIZE

## Shorten table 
with open(filename, 'rb') as reader:
    index = 0
    while index < CountFileObjects and index < 1000000:
        data = unpack('<20HlLL', reader.read(HEADER_SIZE))
        result = getDictionaryFromData(data)
        currentFrameRow = pd.DataFrame.from_dict(result)
        if (recordDF is None):
            recordDF = currentFrameRow
        else:
            recordDF = pd.concat([recordDF, currentFrameRow])
        index += 1

#%% Preprocess Time
recordDF = preprocessTimestamp(recordDF)

# %% Plot
print(filename)
plotPiezoAccelerometersSensors(recordDF, filename)
# plot_sensos(recordDF, filename)
plot_fabric4(recordDF, filename)
plot_fabric3(recordDF, filename)
# plotSensors(recordDF.loc[(recordDF['Seconds'] > 0.5) & (recordDF['Seconds'] < 8.5)], filename) # Variation to view specific time
#%%
recordDF.to_csv('./' + filename + '.csv', index = False, header=True)

# %% Analysze Shot in Walk
import stumpy

#%%

walk_name = 'walk-v3-bag'
walk_df = pd.read_csv('./' + walk_name + '.csv')
walk_df = walk_df.astype('float')

walk_df = walk_df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4", "fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7"})
#%%
clear_walk = walk_df.loc[(walk_df['Seconds'] > 2.1) & (walk_df['Seconds'] < 9), ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']]
shot_df = recordDF.copy()
shot_df = shot_df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4", "fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7"})

# %% Pick shot-1 from target3.
shot1_df = shot_df.loc[(shot_df['Seconds'] > 22.55) & (shot_df['Seconds'] < 22.8), ['fsr-2', 'Seconds']].copy()
integral_shot1_df = shot1_df.copy()
shot1_df = shot1_df.drop(['Seconds'], axis=1)
shot1_df = shot1_df.astype('float')

# %% Search frame

def searchFastPatternMatching(Q_df, T_df, key):
    plt.clf()
    distance_profile = stumpy.mass(Q_df, T_df)
    idx = np.argmin(distance_profile)

    print(f"The nearest neighbor to `Q_df` is located at index {idx} in `T_df`")
    
    # Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
    Q_z_norm = stumpy.core.z_norm(Q_df.values)
    nn_z_norm = stumpy.core.z_norm(T_df.values[idx:idx+len(Q_df)])

    plt.suptitle('Comparing Shot in Walk', fontsize='20')
    plt.xlabel('Timestamp', fontsize ='20')
    plt.ylabel(key, fontsize='20')
    plt.plot(Q_z_norm, lw=2, color="C1", label="shot-pattern-fsr")
    plt.plot(nn_z_norm, lw=2, label=key)
    plt.legend()
    plt.show()
# ..
T_df = clear_walk # Pick series
Q_df = shot1_df # Set pattern.

searchFastPatternMatching(Q_df, T_df['fsr-3'])
# %%
for key in ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']:
    searchFastPatternMatching(Q_df, T_df[key], key)


# %%
# Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
def searchFastMultiPatternMatching(Q_df, T_df, key):
    plt.clf()
    matches = stumpy.match(Q_df, T_df)
    Q_z_norm = stumpy.core.z_norm(Q_df.values)

    print('matches:')
    print(matches)

    plt.suptitle('Comparing The Query To All Matches (Default max_distance)', fontsize='15')
    plt.xlabel('Timestamp', fontsize ='15')
    plt.ylabel(key, fontsize='15')
    for match_distance, match_idx in matches:
        match_z_norm = stumpy.core.z_norm(T_df.values[match_idx:match_idx+len(Q_df)])
        plt.plot(match_z_norm, lw=2)
    plt.plot(Q_z_norm, lw=4, color="black", label="Query Subsequence, shot")
    plt.legend()
    plt.show()

#%% ..
for key in ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']:
    searchFastMultiPatternMatching(Q_df['fsr-2'], T_df[key], key)


# %%
Q_df.shape[0]
# %% test...
import numpy.testing as npt
from matplotlib.patches import Rectangle

# %%
_T_df = pd.read_csv("https://zenodo.org/record/4276393/files/Fast_Pattern_Searching_robot_dog.csv?download=1")
_T_df.head()
# %%
plt.clf()
plt.suptitle('Sony AIBO Robot Dog Dataset, T_df', fontsize='15')
plt.xlabel('Timestamp', fontsize ='15')
plt.ylabel('FSRs', fontsize='15')
plt.plot(_T_df)
plt.text(2000, 4.5, 'Cement', color="black", fontsize=10)
plt.text(10000, 4.5, 'Cement', color="black", fontsize=10)
ax = plt.gca()
rect = Rectangle((5000, -4), 3000, 10, facecolor='lightgrey')
ax.add_patch(rect)
plt.text(6000, 4.5, 'Carpet', color="black", fontsize=10)
plt.show()

# %%
# _Q_df = pd.read_csv("https://zenodo.org/record/4276880/files/carpet_query.csv?download=1")

plt.suptitle('Pattern or Query Subsequence, Q_df', fontsize='30')
plt.xlabel('Time', fontsize ='15')
plt.ylabel('FSR', fontsize='15')
plt.plot(Q_df, lw=2, color="C1")  # Walking on cement
plt.show()
# %%
# Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
matches = stumpy.match(Q_df["fsr-2"], T_df["fsr-1"])
Q_z_norm = stumpy.core.z_norm(Q_df.values)

plt.suptitle('Comparing The Query To All Matches (Default max_distance)', fontsize='30')
plt.xlabel('Time', fontsize ='20')
plt.ylabel('Acceleration', fontsize='20')
for match_distance, match_idx in matches:
    match_z_norm = stumpy.core.z_norm(T_df.values[match_idx:match_idx+len(Q_df)])
    plt.plot(match_z_norm, lw=2)
plt.plot(Q_z_norm, lw=4, color="black", label="Query Subsequence, Q_df")
plt.legend()
plt.show()
# %%
Q_df.values
# %%
# print(_T_df["Acceleration"])
print(Q_df['fsr-2'])
# %%
# print(_Q_df)
integral_shot1_df['fsr-2'] = integral_shot1_df['fsr-2'].apply(lambda x: 1/x)
integral_shot1_df.head()
# %% 
def plotFrame(df):

    # plt.clf()
    # plt.suptitle('Opposite Signal', fontsize='20')
    # plt.xlabel('Seconds', fontsize ='15')
    # plt.ylabel('fsr-2', fontsize='15')
    # plt.plot(df, lw=2, color="C1")
    # plt.show()
    sns.lineplot(x="Seconds", y="fsr-2", data=df)
    plt.xticks(rotation=15)
    plt.title('Reveresed Walk - Integrals')
    plt.show()

plotFrame(integral_shot1_df)
# %%
from scipy import integrate
temp = integral_shot1_df.copy()
temp['fsr-2'] = integral_shot1_df['fsr-2'].rolling(50).apply(integrate.trapz)
# temp[['Seconds']] = integral_shot1_df[['Seconds']].copy()
temp = temp.dropna()
temp.head(100)
# temp.tail()
plotFrame(temp)
# %%
temp = walk_df.copy()
temp['fsr-2'] = walk_df['fsr-2'].apply(lambda x: 1/x)
temp['fsr-2'] = T_df['fsr-2'].rolling(400).apply(integrate.trapz)
temp = temp.dropna()
# temp.head(100)

plotFrame(temp)
# %% Fast Fourier Transform
from numpy.fft import fft, ifft

temp = walk_df.copy()
X = fft(temp['fsr-2'])
N = len(X)
n = np.arange(N)
# get the sampling rate
sr = 2000
ts = 1.0/sr
T = N/sr
freq = n/T 

# Get the one-sided specturm
n_oneside = N//2
# get the one side frequency
f_oneside = freq[:n_oneside]

plt.figure(figsize = (12, 6))
plt.plot(f_oneside, np.abs(X[:n_oneside]), 'b')
plt.xlabel('Freq (Hz)')
plt.ylabel('FFT Amplitude |X(freq)|')
plt.show()
# %%
temp = walk_df.copy()
X = fft(temp['fsr-2'])
# sampling rate
sr = 2000
# sampling interval
ts = 1.0/sr
t = np.arange(1,ts)

plt.figure(figsize = (8, 6))
plt.plot(t, X, 'r')
plt.ylabel('Amplitude')

plt.show()

# %%
from statsmodels.tsa.seasonal import seasonal_decompose

decomposition = seasonal_decompose(T_df['fsr-3'], model='multiplicative', freq=(2000)).plot()
#%%
decomposition = seasonal_decompose(Q_df['fsr-2'], model='multiplicative')

trend    = decomposition.trend
seasonal = decomposition.seasonal
residual = decomposition.resid
# %%
f = 200 # frequency
Fs = 2000 # sampling rate
t = np.arange(0,1,1/Fs)
n = np.size(len(T_df['fsr-3']))

from scipy import fftpack
y_fft = fftpack.fft(T_df['fsr-3'])

fr = Fs/2 * np.linspace(0,1,int(n/2))
y_m = 2/n * abs(y_fft[0:np.size(fr)])
fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(15,5))
ax[0].plot(t, y)    # plot time series
ax[1].stem(fr, y_m) # plot freq domain
# %%
# apply fast fourier transform and take absolute values
y = T_df['fsr-2'].copy()
y 
f=abs(np.fft.fft(y))

# get the list of frequencies
num=np.size(len(y))
freq = [i / num for i in list(range(num))]

# get the list of spectrums
spectrum=f.real*f.real+f.imag*f.imag
nspectrum=spectrum/spectrum[0]

# plot nspectrum per frequency, with a semilog scale on nspectrum
plt.semilogy(freq,nspectrum)

# %% 
from statsmodels.tsa.stattools import acovf,acf,pacf,pacf_yw,pacf_ols
from statsmodels.graphics.tsaplots import plot_acf,plot_pacf

# Lag plots
from pandas.plotting import lag_plot
lag_plot(Q_df['fsr-1'], lag=1000)
# for key in ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']:
# %%
import statsmodels.tsa.api as smt

cov_df = walk_df.loc[(walk_df['Seconds'] > 3)&(walk_df['Seconds']<4), ['fsr-1', 'fsr-2', 'Seconds']].copy()

all_keys = ['fsr-1', 'fsr-2']
cov_walk = np.cov(cov_df, bias=True)
sns.heatmap(cov_walk, annot=True, fmt='g', xticklabels=all_keys, yticklabels=all_keys)
plt.show()
# %%
print(conv_df)

# %%

import seaborn as sns
import matplotlib.pyplot as plt


#%%
# data = np.array()
# data = T_df[4000:16000].copy()


data = shot_df.loc[(shot_df['Seconds'] > 22.55) & (shot_df['Seconds'] < 22.8), ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'Seconds']].copy()

# %%
key_method = 'kendall' # spearman
corr = data.corr(method=key_method) # for Kendall correlogram
# corr = sensorsDF.corr(method='spearman') # for Spearman correlogram
f, ax = plt.subplots(figsize=(11, 9)) 

cmap="RdYlBu" # for Kendall correlogram
pal = sns.color_palette("RdGy_r") # for Spearman correlogram reversed color palette
cmap=pal # for Spearman correlogram
# Step 5: Drawing the correlogram heatmap
sns.heatmap(corr, cmap=cmap, center=0, annot=True, annot_kws={"size":12},
square=True, linewidths=.05, linecolor='grey',
cbar=True, mask=False, cbar_kws={"shrink": .5}, )
# Step 6: Adding titles, adjusting subplots and labelling x/y ticks
plt.title('Shot 1 - experiment 4' + key_method + ' correlation for the environmental factors', fontsize=13, fontfamily='serif') 
plt.subplots_adjust(bottom=0.20,top=0.90, right=0.90, left=0.10) 
plt.xticks(rotation=30, size=9)
plt.yticks(rotation=0, size=9)
plt.show()

# %%
plt.clf()
# data = walk_df.loc[(walk_df['Seconds'] > 2) & (walk_df['Seconds'] < 20), ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'Seconds']].copy()
# data = data.drop(['Seconds'], axis=1)
cov = data.cov()
rounded_cov = cov.copy()

for key in ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7']:
    rounded_cov[key] = cov[key].map(lambda x: round(x, 2))

cmap="RdYlBu" # for Kendall correlogram
pal = sns.color_palette("RdGy_r") # for Spearman correlogram reversed color palette
cmap=pal # for Spearman correlogram
# Step 5: Drawing the correlogram heatmap

sns.heatmap(rounded_cov, cmap=cmap, center=0, annot=True, annot_kws={"size":6},
square=True, linewidths=.05, linecolor='grey', cbar=True, mask=False)
# Step 6: Adding titles, adjusting subplots and labelling x/y ticks
plt.title('Autocovariance for Shot 1', fontsize=13, fontfamily='serif')
# plt.subplots_adjust(bottom=0.20,top=0.90, right=0.90, left=0.10)
plt.xticks(rotation=30, size=18)
plt.yticks(rotation=0, size=18)
plt.figure(figsize=(2000, 2000))
plt.show()


# %% Thesis
walk_v2_df = pd.read_csv('./v2-pants-walk.csv')
# walk_v2_df = preprocessTimestamp(walk_v2_df)
walk_v2_df = walk_v2_df.loc[(walk_v2_df['Seconds']>=10) & (walk_v2_df['Seconds']<=36), ['fsr[0]','fsr[1]','fsr[2]','fsr[3]', 'fsr[8]', 'fsr[9]', 'fsr[10]', 'fsr[12]',  'Seconds']]
data = walk_v2_df.drop('Seconds', axis=1)

# %%
plot_sensors(walk_v2_df, 'Office Walk')
# %%

# %% View all shots in frame
shot1_df = shot_df.loc[(shot_df['Seconds'] > 22.55) & (shot_df['Seconds'] < 22.8), ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'Seconds']].copy()
integral_shot1_df = shot1_df.copy()
shot1_df = shot1_df.drop(['Seconds'], axis=1)
shot1_df = shot1_df.astype('float')
data = shot1_df
# %%
# cov['fsr-1'] = cov['fsr-1'].map('${:,.2f}'.format)
cov = data.cov()

# %%


# %%
data = walk_df.loc[(walk_df['Seconds'] > 2) & (walk_df['Seconds'] < 20), ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'Seconds']].copy()
data = data.drop(['Seconds'], axis=1)
data.head()
# %%

from statsmodels.tsa.seasonal import seasonal_decompose

decomposition = seasonal_decompose(data['fsr-6'], model='multiplicative', freq=(50)).plot()

# %%
