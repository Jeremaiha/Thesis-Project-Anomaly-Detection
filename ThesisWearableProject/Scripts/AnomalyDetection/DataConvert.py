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
    # temp_df = temp_df.rename(columns={"accelerometer[0]":"acc-X", "accelerometer[1]":"acc-Y", "accelerometer[2]":"acc-Z"})
    fig,ax =  plt.subplots( 2, 2,
                        figsize = ( 10, 8))

    X_label = 'Seconds'

    sns.lineplot( x = X_label, y = "piezo", 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = "acc-x", 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = "acc-y", 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = "acc-z", 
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
    
    sns.lineplot(x = X_label, y = "fsr-8", 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def plot_fabric4(df, filename):
    temp_df = df.copy()
    # temp_df = temp_df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4"})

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
    # temp_df = temp_df.rename(columns={"fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7"})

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

def plot_fabric(df, keys):
    temp_df = df.copy()
    # temp_df = temp_df.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4"})

    X_label = 'Seconds'

    fig,ax =  plt.subplots( 2, 2,
                       figsize = ( 10, 8))
    sns.lineplot( x = X_label, y = keys[0], 
                color = 'r', data = temp_df, 
                ax = ax[0][0])
    
    ax[0][0].tick_params(labelrotation = 25)
    sns.lineplot( x = X_label, y = keys[1], 
                color = 'g', data = temp_df,
                ax = ax[0][1])
    
    ax[0][1].tick_params(labelrotation = 25)
    sns.lineplot(x = X_label, y = keys[2], 
                color = 'b', data = temp_df,
                ax = ax[1][0])
    
    ax[1][0].tick_params(labelrotation = 25)
    
    sns.lineplot(x = X_label, y = keys[3], 
                color = 'y', data = temp_df, 
                ax = ax[1][1])
    
    ax[1][1].tick_params(labelrotation = 25)
    fig.tight_layout(pad = 1.2)

def getDictionaryFromData(binaryObject):
    frame = {
        'piezo': [binaryObject[0]],
        'acc-x': [binaryObject[1]],
        'acc-y': [binaryObject[2]],
        'acc-z': [binaryObject[3]],
        'fsr-1': [binaryObject[4]],
        'fsr-2': [binaryObject[5]],
        'fsr-3': [binaryObject[6]],
        'fsr-4': [binaryObject[7]],
        'fsr-5': [binaryObject[8]],
        'fsr-6': [binaryObject[9]],
        'fsr-7': [binaryObject[10]],
        'fsr-8': [binaryObject[11]],
        'fsr-9': [binaryObject[12]],
        'fsr-10': [binaryObject[13]],
        'fsr-11': [binaryObject[14]],
        'fsr-12': [binaryObject[15]],
        # 'fsr[12]': [binaryObject[16]],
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
filename = 'Binary_REC_smallBallThrow.BIN'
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

#%% Reload from csv
print(os.path.getsize(filename) / HEADER_SIZE)
#%% Preprocess Time
recordDF = preprocessTimestamp(recordDF)

# %% Plot
# recordDF[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8', 'fsr-9', 'fsr-10', 'fsr-11', 'fsr-12']] = recordDF[['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7', 'fsr-8', 'fsr-9', 'fsr-10', 'fsr-11', 'fsr-12']].rolling(window=1000).mean()
# recordDF = recordDF.dropna()

# plotPiezoAccelerometersSensors(recordDF, filename)
# plot_sensos(recordDF, filename)
plot_fabric(recordDF, ['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4'])
plot_fabric(recordDF, ['fsr-5', 'fsr-6', 'fsr-7', 'fsr-8'])
plot_fabric(recordDF, ['fsr-9', 'fsr-10', 'fsr-11', 'fsr-12'])
# plot_fabric3(recordDF, filename)
# plotSensors(recordDF.loc[(recordDF['Seconds'] > 0.5) & (recordDF['Seconds'] < 8.5)], filename) # Variation to view specific time
#%%
recordDF.to_csv('./' + filename + '.csv', index = False, header=True)


#%%

# %%
filename = 'VALS_walking'
frame = pd.read_csv('VALS_walking.csv')

plotPiezoAccelerometersSensors(frame, filename)
plot_fabric4(frame, filename)
plot_fabric3(frame, filename)
# %%
