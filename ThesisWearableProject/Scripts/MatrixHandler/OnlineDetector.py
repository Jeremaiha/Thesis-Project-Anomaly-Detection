#%%

import pandas as pd
import stumpy
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from matplotlib.patches import Rectangle
import datetime as dt

plt.style.use('https://raw.githubusercontent.com/TDAmeritrade/stumpy/main/docs/stumpy.mplstyle')
#%%
steam_df = pd.read_csv("https://zenodo.org/record/4273921/files/STUMPY_Basics_steamgen.csv?download=1")
steam_df.head()

# %%
# shot_df = pd.read_csv('./exp4_shot1_target3_2k_shots.csv')
walk_df = pd.read_csv('./test-v2-10Pushups.csv')

# shot_df = shot_df.rolling(window=1000).mean()
walk_df = walk_df.iloc[1000:37000].rolling(window=250).mean()

#%%
# shot_df = shot_df.iloc[2000:82000]
walk_df = walk_df.iloc[4000:31000]
# %%
# shot_df['fsr-7'].plot()
walk_df['fsr-7'].plot()

# %%
frame = walk_df['fsr-7']
m = 2000
mp = stumpy.stump(frame, m)
motif_idx = np.argsort(mp[:, 0])[0]
print(f"The motif is located at index {motif_idx}")

# %%
nearest_neighbor_idx = mp[motif_idx, 1]
print(f"The nearest neighbor is located at index {nearest_neighbor_idx}")

# %%
fig, axs = plt.subplots(2, sharex=True, gridspec_kw={'hspace': 0})
plt.suptitle('Motif (Pattern) Discovery', fontsize='30')

axs[0].plot(frame.values, scalex=True)
axs[0].set_ylabel('fsr value', fontsize='20')
rect = Rectangle((motif_idx, 0), m, 40, facecolor='lightgrey')
# axs[0].add_patch(rect)
rect = Rectangle((nearest_neighbor_idx, 0), m, 40, facecolor='lightgrey')
axs[0].add_patch(rect)
axs[1].set_xlabel('Time', fontsize ='20')
axs[1].set_ylabel('Matrix Profile', fontsize='20')
axs[1].axvline(x=motif_idx, linestyle="dashed")
axs[1].axvline(x=nearest_neighbor_idx, linestyle="dashed")
axs[1].plot(mp[:, 0])
plt.show()

# %%
frame.plot()
# %%
mp[motif_idx, 0]
# %% Find potential anomalies
discord_idx = np.argsort(mp[:, 0])[-1]
print(f"The discord is located at index {discord_idx}")
# %%
nearest_neighbor_distance = mp[discord_idx, 0]
print(f"The nearest neighbor subsequence to this discord is {nearest_neighbor_distance} units away")

# %%
fig, axs = plt.subplots(2, sharex=True, gridspec_kw={'hspace': 0})
plt.suptitle('Discord (Anomaly/Novelty) Discovery', fontsize='30')

axs[0].plot(frame.values)
axs[0].set_ylabel('fsr Value', fontsize='20')
rect = Rectangle((discord_idx, 0), m, 40, facecolor='lightgrey')
axs[0].add_patch(rect)
axs[1].set_xlabel('Time', fontsize ='20')
axs[1].set_ylabel('Matrix Profile', fontsize='20')
axs[1].axvline(x=discord_idx, linestyle="dashed")
axs[1].plot(mp[:, 0])
plt.show()
# %%
mp[motif_idx, 0]
#%%
mp[nearest_neighbor_idx, 0]
# %%
motif_idx
# %%
nearest_neighbor_idx
# %%
mp[discord_idx, 0]
# %%
