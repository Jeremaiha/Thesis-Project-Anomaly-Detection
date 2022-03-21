#%%
import numpy as np
import pandas as pd
import seaborn as sns  # visualization library
import matplotlib.pyplot as plt  # another visualization library


#%%
df = pd.read_csv('./FreeFall-Book.csv')

#%%
# df['fsr-2'].plot()
df['fsr-3'].iloc[13000:16500].plot()
df['fsr-3'].iloc[13000:16500].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[6850:8400].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[5550:6800].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[5150:5700].rolling(window=50).mean().dropna().plot()
# df['fsr-3'].iloc[6800:7050].rolling(window=50).mean().dropna().plot()
# df['fsr[3]'].iloc[56000:57600].rolling(window=50).mean().dropna().plot()
# df['fsr[3]'].iloc[44600:45000].plot()
# %%
