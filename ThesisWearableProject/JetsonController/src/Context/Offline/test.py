#%%
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from statsmodels.tsa.seasonal import seasonal_decompose
from dateutil.parser import parse

#%%
def computeStatistics(data=None):
    # pandas_df = futureDF.compute('threads')

    key_method = 'spearman' # spearman
    corr = data.corr(method=key_method) # for Kendall correlogram
    # corr = sensorsDF.corr(method='spearman') # for Spearman correlogram
    f, ax = plt.subplots(figsize=(11, 9)) 

    cmap="RdYlBu"
    pal = sns.color_palette("RdGy_r")
    cmap=pal

    sns.heatmap(corr, cmap=cmap, center=0, annot=True, annot_kws={"size":12}, square=True, linewidths=.05, linecolor='grey', cbar=True, mask=False, cbar_kws={"shrink": .5})
    
    plt.title('Mariana Trench: ' + key_method + ' correlation for the environmental factors', fontsize=13, fontfamily='serif') 
    plt.subplots_adjust(bottom=0.20,top=0.90, right=0.90, left=0.10) 
    plt.xticks(rotation=30, size=9)
    plt.yticks(rotation=0, size=9)
    plt.show()

#%%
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
    result_mul.plot().suptitle('Multiplicative Decompose', fontsize=13)
    result_add.plot().suptitle('Additive Decompose', fontsize=13)
    plt.show()
    
    # Actual Values = Product of (Seasonal * Trend * Resid)
    df_reconstructed = pd.concat([result_mul.seasonal, result_mul.trend, result_mul.resid, result_mul.observed], axis=1)
    df_reconstructed.columns = ['seas', 'trend', 'resid', 'actual_values']
    df_reconstructed.head()


columnName = 'Acc-X'
computeSeasonalDecomposition(pandas_df.iloc[10000:70000], column_key=columnName)

# for (columnName, columnData) in pandas_df.iteritems():
    # computeSeasonalDecomposition(pandas_df.iloc[10000:70000], column_key=columnName)
    

#%%
pandas_df = pd.read_csv('./thesis-office-walk.csv')
# pandas_df.to_csv('thesis-office-walk.csv', header=True, index=False)
pandas_df.head()

# %%

computeStatistics(pandas_df)

# %% Prepare for Yarik
# pandas_df = pd.read_csv('./preprocessed_office-walk.csv')
pandas_df.drop(['T-Micro', 'T-Sec'], axis=1, inplace=True)
pandas_df.head()

# %%
# pandas_df = pandas_df.rename(columns={'accelerometer[0]':'Acc-X', 'accelerometer[1]':'Acc-Y', 'accelerometer[2]':'Acc-Z', 'Seconds':'Timestamp', 'fsr[0]':'fsr-0', 'fsr[1]':'fsr-1', 'fsr[2]':'fsr-2', 'fsr[3]':'fsr-3', 'fsr[8]':'fsr-4', 'fsr[9]':'fsr-5', 'fsr[10]':'fsr-6', 'fsr[12]':'fsr-7'})
# pandas_df.head()
# pandas_df.to_csv('thesis-office-walk.csv', header=True, index=False)
# %%

# %%
