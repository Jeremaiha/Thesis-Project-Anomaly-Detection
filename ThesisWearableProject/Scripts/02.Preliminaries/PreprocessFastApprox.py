#%% Imports
import pandas as pd
import stumpy
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.style.use('https://raw.githubusercontent.com/TDAmeritrade/stumpy/main/docs/stumpy.mplstyle')

# %%
walk_frames = []
walk_frames.append(pd.read_csv('./Walk/01_Walk_Home.csv'))
walk_frames.append(pd.read_csv('./Walk/02_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/03_Office_Walk.csv'))
walk_frames.append(pd.read_csv('./Walk/04_Office_Walk.csv'))


# %%
data = walk_frames[3].iloc[20000:70000]
data = data.astype('float')
# %%
data[['fsr-1']].plot()
# %%
m = 640
mp = stumpy.stump(data['fsr-1'], m)
true_P = mp[:, 0]

fig, axs = plt.subplots(2, sharex=True, gridspec_kw={'hspace': 0})
plt.suptitle('Motif (Pattern) Discovery', fontsize='25')

axs[0].plot(data['fsr-1'].values)
axs[0].set_ylabel('fsr 1', fontsize='20')
rect = Rectangle((643, 0), m, 40, facecolor='lightgrey')
axs[0].add_patch(rect)
rect = Rectangle((8724, 0), m, 40, facecolor='lightgrey')
axs[0].add_patch(rect)
axs[1].set_xlabel('Time', fontsize ='20')
axs[1].set_ylabel('Matrix Profile', fontsize='20')
axs[1].axvline(x=643, linestyle="dashed")
axs[1].axvline(x=8724, linestyle="dashed")
axs[1].plot(true_P)
plt.show()
# %%
def compare_approximation(true_P, approx_P):
    fig, ax = plt.subplots(gridspec_kw={'hspace': 0})

    ax.set_xlabel('Time', fontsize ='20')
    ax.axvline(x=643, linestyle="dashed")
    ax.axvline(x=8724, linestyle="dashed")
    ax.set_ylim((5, 28))
    ax.plot(approx_P, color='C1', label="Approximate Matrix Profile")
    ax.plot(true_P, label="True Matrix Profile")
    ax.legend()
    plt.show()

#%%
approx = stumpy.scrump(data['fsr-1'], m, percentage=0.01, pre_scrump=False)

approx.update()

approx_P = approx.P_

#%%
seed = np.random.randint(100000)
np.random.seed(seed)
approx = stumpy.scrump(data['fsr-1'], m, percentage=0.01, pre_scrump=False)

# %%
compare_approximation(true_P, approx_P)
# %%
for _ in range(9):
    approx.update()

approx_P = approx.P_

compare_approximation(true_P, approx_P)


# %%
approx = stumpy.scrump(data['fsr-1'], m, percentage=0.01, pre_scrump=True, s=None)
approx.update()
approx_P = approx.P_
compare_approximation(true_P, approx_P)
# %%
