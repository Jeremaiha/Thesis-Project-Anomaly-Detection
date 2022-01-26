#%%
#%%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

#
# Load AutoReg class from statsmodels.tsa.ar_model module
#
from statsmodels.tsa.ar_model import AutoReg

#%%
walk_frames = pd.read_csv('./Walk/04_Office_Walk.csv')
# data = walk_frames['Acc-Z']
# data = walk_frames['piezo']
data = walk_frames['fsr-1'].iloc[20000:70000]
# data = data.iloc[50000:60000]
data.plot()
# %% Moving average
data.rolling(window=2000).mean().plot()

# %% Hodrick-Prescott Filter
gdp_cycle, gdp_trend = sm.tsa.filters.hpfilter(data)

gdp_decomp = data.copy()
gdp_decomp["cycle"] = gdp_cycle
gdp_decomp["trend"] = gdp_trend

fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(111)
gdp_decomp.plot(ax=ax, fontsize=16)
legend = ax.get_legend()
legend.prop.set_size(20)


# %% BK

bk_cycles = sm.tsa.filters.bkfilter(data)
fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111)
bk_cycles.plot(ax=ax, style=["r--", "b-"])

# %%
cf_cycles, cf_trend = sm.tsa.filters.cffilter(data)
print(cf_cycles.head(10))

fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111)
cf_cycles.plot(ax=ax, style=["r--", "b-"])
# %%
