#%%
import pandas as pd

#%%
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

#%%

pandas_df = pd.read_csv('./v2-office-walk.csv')
pandas_df.head()
# %%
