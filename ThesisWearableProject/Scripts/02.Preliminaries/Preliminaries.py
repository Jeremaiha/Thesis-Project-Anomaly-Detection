#%%
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose
from dateutil.parser import parse


#%% [1] Load Data
walk_frames = []
walk_frames.append(pd.read_csv('./Walk/01_Walk_Home.csv'))
walk_frames.append(pd.read_csv('./Walk/02_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/03_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/04_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/05_Travel.csv'))
# walk_frames.append(pd.read_csv('./Walk/Binary_standby.csv'))


#%%
obj = pd.read_csv('./Walk/04_Office_Walk.csv')
# obj = preprocessTimestamp(obj)
obj['fsr-3'].plot()
#%% Rename and change

# obj = obj.rename(columns={"Seconds": "Timestamp",
#         "Acc-x": "acc-x",
#         "Acc-y": "acc-y", 
#         "Acc-z": "acc-z"})
# obj = obj.rename(columns={"fsr[0]":"fsr-1", "fsr[1]":"fsr-2", "fsr[2]":"fsr-3", "fsr[3]":"fsr-4", "fsr[8]":"fsr-5", "fsr[9]":"fsr-6", "fsr[10]":"fsr-7"})
obj.drop(['T-Micro'], axis=1, inplace=True)

obj.head()
obj.to_csv('./StandBy.csv', header=True, index=False)

#%% [2] Load Features
def computeStatistics(data, key_method='pearson'):
    # pandas_df = futureDF.compute('threads')

    # key_method = 'pearson' # spearman
    corr = data.corr(method=key_method) # for Kendall correlogram
    # corr = sensorsDF.corr(method='spearman') # for Spearman correlogram
    f, ax = plt.subplots(figsize=(11, 9)) 

    cmap="RdYlBu"
    pal = sns.color_palette("RdGy_r")
    cmap=pal

    sns.heatmap(corr, cmap=cmap, center=0, annot=True, annot_kws={"size":12}, square=True, linewidths=.05, linecolor='grey', cbar=True, mask=False, cbar_kws={"shrink": .5})
    
    plt.title('Mariana Trench: ' + key_method + ' correlation X<t>, X<t+k>', fontsize=13, fontfamily='serif') 
    plt.subplots_adjust(bottom=0.20,top=0.90, right=0.90, left=0.10) 
    plt.xticks(rotation=30, size=9)
    plt.yticks(rotation=0, size=9)
    plt.show()

def computeAutocorrelationStatistics(data, key_method='pearson'):
    # pandas_df = futureDF.compute('threads')

    # key_method = 'pearson' # spearman
    autocorr = data.autocorr(lag=2000) # for Kendall correlogram
    # corr = sensorsDF.corr(method='spearman') # for Spearman correlogram
    f, ax = plt.subplots(figsize=(11, 9)) 

    cmap="RdYlBu"
    pal = sns.color_palette("RdGy_r")
    cmap=pal

    sns.heatmap(autocorr, cmap=cmap, center=0, annot=True, annot_kws={"size":12}, square=True, linewidths=.05, linecolor='grey', cbar=True, mask=False, cbar_kws={"shrink": .5})
    
    plt.title(key_method + ' autocorrelation X<t>, X<t+k>', fontsize=13, fontfamily='serif') 
    plt.subplots_adjust(bottom=0.20,top=0.90, right=0.90, left=0.10) 
    plt.xticks(rotation=30, size=9)
    plt.yticks(rotation=0, size=9)
    plt.show()

def computeAutoCorrelation(data, key):
    pd.plotting.autocorrelation_plot(data[key])


def computeSeasonalDecomposition(data, column_key):

    # data['Timestamp'] = pd.to_datetime(data['Timestamp'])
    # data = data.set_index('Timestamp').asfreq('D')
    # result = seasonal_decompose(data, model='ad')

    # from pylab import rcParams
    # rcParams['figure.figsize'] = 12,5
    # result.plot();

    # Multiplicative Decomposition 
    result_mul = seasonal_decompose(data[column_key], model='multiplicative', freq=2000)

    # Additive Decomposition
    result_add = seasonal_decompose(data[column_key], model='additive', freq=2000)

    plt.rcParams.update({'figure.figsize': (14,14)})

    file_figure = './' + column_key + '_Additive' + '.png'

    result_add.plot().suptitle('Additive Decompose', fontsize=12)
    plt.savefig(file_figure)

    result_mul.plot().suptitle('Multiplicative Decompose', fontsize=12)
    file_figure = './' + column_key + '_Multiplication' + '.png'
    plt.savefig(file_figure)

    # plt.show()
    
    # Actual Values = Product of (Seasonal * Trend * Resid)
    df_reconstructed = pd.concat([result_mul.seasonal, result_mul.trend, result_mul.resid, result_mul.observed], axis=1)
    df_reconstructed.columns = ['seas', 'trend', 'resid', 'actual_values']
    df_reconstructed.head()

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
        counter = int(countSamplingPerSecond[indexOfSeconds]) -1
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

# %% [3] View Time-Series Analysis
# obj = walk_frames[3]
computeSeasonalDecomposition(obj.iloc[28000:33000].rolling(window=200).mean().dropna(), column_key='fsr-2')

# columns = pandas_df.columns

# for columnName in columns:
    # computeSeasonalDecomposition(officeWalk_df.iloc[10000:70000], column_key=columnName)
    # break



# for (columnName, columnData) in pandas_df.iteritems():
    # computeSeasonalDecomposition(pandas_df.iloc[10000:70000], column_key=columnName)
    
#%%
obj.head()

noTimestampObj = obj.copy()
noTimestampObj = noTimestampObj.drop(['Timestamp'], axis=1)
computeStatistics(noTimestampObj.iloc[20000:30000], key_method='kendall')

# %% Prepare for autocorr
# computeAutocorrelationStatistics(noTimestampObj.iloc[20000:30000])
noTimestampObj['fsr-0'].iloc[10000:20000].plot()
# obj = noTimestampObj.iloc[20000:70000].copy()
# computeAutoCorrelation(obj, key='fsr-0')

# %%
from pandas.plotting import autocorrelation_plot
# autocorrelation_plot(obj[['Acc-X', 'Acc-Y', 'Acc-Z']])
autocorrelation_plot(obj[['fsr-0', 'fsr-1', 'fsr-2']])
# autocorrelation_plot(obj[['Acc-X', 'Acc-Y', 'Acc-Z']].iloc[20000:70000])

# import statsmodels.api as sm


# print(pd.Series(sm.tsa.acf(obj['fsr-1'], nlags=2000)))

# pandas_df = pandas_df.rename(columns={'accelerometer[0]':'Acc-X', 'accelerometer[1]':'Acc-Y', 'accelerometer[2]':'Acc-Z', 'Seconds':'Timestamp', 'fsr[0]':'fsr-0', 'fsr[1]':'fsr-1', 'fsr[2]':'fsr-2', 'fsr[3]':'fsr-3', 'fsr[8]':'fsr-4', 'fsr[9]':'fsr-5', 'fsr[10]':'fsr-6', 'fsr[12]':'fsr-7'})
# pandas_df.head()
# pandas_df.to_csv('thesis-office-walk.csv', header=True, index=False)
# %%
from statsmodels.graphics.tsaplots import plot_acf
import matplotlib.pyplot as plt
# Use the Autocorrelation function
# from the statsmodel library passing
# our DataFrame object in as the data
# Note: Limiting Lags to 50
data = obj['Acc-X'].copy()
data = data.iloc[20000:70000]
plot_acf(data)
# Show the AR as a plot
plt.show()
# %%
obj[['fsr-1', 'fsr-2']].head()

# %%

Xi = np.array(obj[['fsr-1', 'fsr-2', 'piezo']])
# Xi = np.array([1, 2, 3, 4, 5, 1, 2, 3, 4, 5, 1, 2, 3, 4, 5])
N = np.size(Xi)
k = 2000
Xs = np.average(Xi)

def autocovariance(Xi, N, k, Xs):
    autoCov = 0
    for i in np.arange(0, N-k):
        autoCov += ((Xi[i+k])-Xs)*(Xi[i]-Xs)
    return (1/(N-1))*autoCov

def autocorrelation():
    return autocovariance(Xi, N, k, Xs) / autocovariance(Xi, N, 0, Xs)

print("Autocovariance:", autocovariance(Xi, N, k, Xs))
print("Autocorrelation:", autocorrelation())
# %% Try heatmap covariance
import seaborn as sns
import matplotlib.pyplot as plt


# Define a nice color map for our heatmap
def autocovariance_heatmap(autocovObj):
    cmap = sns.diverging_palette(230, 20, as_cmap=True)    
    sns.heatmap(
            data=autocovObj,  # our correlation matrix
            linewidths=0.3,  # the width of lines separating the matrix squares
            square=True,   # enforce 1:1 ratios among correlation cells
            cmap=cmap,  # use the color map we defined above
            vmax=1,  # define the max of our correlation scale
            vmin=-1, # define the min of our correlation scale
            center=0,  # The value at which the color map is centered about (white)
            cbar_kws={"shrink": .75}  # shrink the scale a bit
        )

    # adjust y-axis ticks for legibility
    plt.yticks(rotation=0)  

    # show the heatmap
    plot.show()
#-----
autocovObj = autocovariance(Xi, N, k, Xs)
autocovariance_heatmap(autocovObj)
# %%
import statsmodels.tsa.api as smt

cov_df = obj

all_keys = ['fsr-1', 'fsr-2']
cov_walk = np.cov(cov_df, bias=True)
sns.heatmap(cov_walk, annot=True, fmt='g', xticklabels=all_keys, yticklabels=all_keys)
plt.show()
# %%
obj.drop(['Timestamp', 'Acc-X', 'Acc-Y', 'Acc-Z', 'piezo', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6', 'fsr-7'], axis=1, inplace=True)
# %%
obj = obj.iloc[20000:70000]
# %%
import matplotlib.pyplot as plt
import seaborn as sns
import sklearn
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
 
from scipy.signal import savgol_filter

X2 = savgol_filter(obj, window_length=13, polyorder=3, axis=1)
pca = PCA(n_components=4)
Xs = StandardScaler().fit_transform(X2)
Xpca = pca.fit_transform(Xs)

df = pd.DataFrame(Xpca, columns=['fsr-1', 'fsr-2', 'fsr-3', 'fsr-4'])
sns.pairplot(df)
plt.show()

# %%
