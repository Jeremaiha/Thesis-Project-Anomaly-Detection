
# Offline Globals,
#   - Load data files.
#   - 
#%%
import sys, os
import pandas as pd
import glob

import dask
import dask.dataframe as dd
from dask.distributed import Future
#%%
# df = pd.DataFrame({'team': ['D', 'D', 'E', 'E'],
#                    'points': [6, 4, 4, 7],
#                    'rebounds': [15, 18, 9, 12]})

# # df.to_csv('./existing.csv', mode='w', index=True, header=True)
# df.to_csv('./existing.csv', mode='a', index=True, header=False)
# #%%

# try:
#     pd.read_csv('./Data1/existing.csv')
#     df.to_csv('./Data1/existing.csv', mode='a', index=True, header=False)
# except:
#     df.to_csv('./Data1/existing.csv', mode='w', index=True, header=True)

# #%%
# df
#%%
def read_all_offline_data(client) -> Future:
    
    full_path = path = os.getcwd()
    # dataDirectory = os.path.dirname(full_path) + '/Data/'
    dataDirectory = os.path.dirname(full_path) + '/JetsonController/src/Context/Offline/Data/Walk/'
    dataset_file_names = [f for f in os.listdir(dataDirectory) if f.endswith('.csv')]
    dataset_file_names = list(map(lambda file_name: dataDirectory + file_name, dataset_file_names))
    print(dataset_file_names)
    ddf = dd.read_csv(dataset_file_names)
    ddf = ddf.rename(columns={"Seconds": "Timestamp",
        "accelerometer[0]": "acc-x",
        "accelerometer[1]": "acc-y", 
        "accelerometer[2]": "acc-z", 
        "fsr[0]": "fsr[1]",
        "fsr[1]": "fsr[2]", 
        "fsr[2]": "fsr[3]", 
        "fsr[3]": "fsr[4]",
        "fsr[8]": "fsr[5]",
        "fsr[9]": "fsr[6]", 
        "fsr[10]": "fsr[7]", 
        "fsr[12]": "fsr[8]"}
    )
    ddf = ddf.drop(columns=['T-Sec', 'T-Micro'])
    # return ddf
    remote_ddf_list = client.scatter(ddf)
    # print('type')
    # print(type(remote_ddf_list))
    # print('remote_df:')
    # print(remote_ddf_list)
    # futureRead_head = client.submit(doHead, remote_df_list)
    # futureRead = client.submit(doTail, futureRead_head)

    # return futureRead
    return remote_ddf_list

def computeStatistics(futureDF=None):
    # pandas_df = futureDF.compute('threads')
    pandas_df = pd.read_csv('./v2-office-walk')
    print(pandas_df.head())

    return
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

#%%%
# computeStatistics()