###  Chapter 7 - Results
#%%
import pandas as pd
import stumpy
import random
import numpy as np
import numpy.testing as npt
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import expon
plt.style.use('https://raw.githubusercontent.com/TDAmeritrade/stumpy/main/docs/stumpy.mplstyle')
%matplotlib inline
%config InlineBackend.figure_format='retina'
HAPPY_COLORS_PALETTE = ["#01BEFE", "#FFDD00", "#FF7D00", "#FF006D", "#ADFF02", "#8F00FF"]
sns.set(style='whitegrid', palette='muted', font_scale=1.2)
sns.set_palette(sns.color_palette(HAPPY_COLORS_PALETTE))


#%% Setup
walk_v2 = pd.read_csv('./04_Office_Walk.csv')
walk_v2 = walk_v2.iloc[20000:75000].rolling(window=300).mean().dropna()
walk_v2 = walk_v2[['fsr-1','fsr-2','fsr-3', 'fsr-4', 'fsr-5', 'fsr-6','fsr-7']]
walk_v2.mean(axis=1).plot()
# walk_v2.plot()
# %%
# walk_v3 = pd.read_csv('./walk-slow-clearSurface-noSteep.csv')
walk_v3 = pd.read_csv('./02_Walk.csv')
# walk_v3 = walk_v3.rolling(window=300).mean().dropna()
walk_v3 = walk_v3[['fsr-0','fsr-1','fsr-2', 'fsr-3', 'fsr-4', 'fsr-5', 'fsr-6','fsr-7']]
walk_v3.plot()
#%% Noisy Data
noise_df = walk_v3.applymap(lambda x: x + int(random.uniform(1000, 10000)))

# %% Set Version 2 as Domain, and Query as Version 3.
# Q_df = walk_v3['fsr[1]'].iloc[1500:4500]
Q_df = walk_v2.mean(axis=1).iloc[2000:6000]
# Q_df = Q_df.apply(lambda x: x + random.randint(-100,100))
Q_df.plot()
#%%
# T_df = walk_v3.mean(axis=1)
T_df = noise_df.mean(axis=1)
T_df.plot()
# %%
distance_profile = stumpy.mass(Q_df, T_df)
idx = np.argmin(distance_profile)
print(f"The nearest neighbor to `Q_df` is located at index {idx} in `T_df`")
# %%
Q_z_norm = stumpy.core.z_norm(Q_df.values)
nn_z_norm = stumpy.core.z_norm(T_df.values[idx:idx+len(Q_df)])

plt.suptitle('Comparing The Query To Its Nearest Neighbor', fontsize='20')
plt.xlabel('Timestamp', fontsize ='20')
plt.ylabel('FSR', fontsize='20')
plt.plot(Q_z_norm, lw=2, color="C1", label="Query Subsequence, Q_df")
plt.plot(nn_z_norm, lw=2, label="Nearest Neighbor Subsequence From T_df")
plt.legend()
plt.show()
# %%
matches = stumpy.match(Q_df, T_df)
Q_z_norm = stumpy.core.z_norm(Q_df.values)

plt.suptitle('Comparing The Query To All Matches (Default max_distance)', fontsize='15')
plt.xlabel('Timestamp', fontsize ='20')
plt.ylabel('Norm-FSR', fontsize='20')
for match_distance, match_idx in matches:
    match_z_norm = stumpy.core.z_norm(T_df.values[match_idx:match_idx+len(Q_df)])
    plt.plot(match_z_norm, lw=2)
plt.plot(Q_z_norm, lw=4, color="black", label="Query Subsequence, Q_df")
plt.legend()
plt.show()
# %%
m = Q_df.size
# To set the exclusion zone to zero, set the denominator to np.`inf`
stumpy.config.STUMPY_EXCL_ZONE_DENOM = np.inf

matches_top_16 = stumpy.match(
    Q_df,
    T_df,
    max_distance=np.inf, # set the threshold to infinity include all subsequences
    max_matches=2,      # find the top 16 matches
)
k = 2
idxs = np.argpartition(distance_profile, k)[:k]
idxs = idxs[np.argsort(distance_profile[idxs])]
stumpy.config.STUMPY_EXCL_ZONE_DENOM = 4 # Reset the denominator to its default value
result = npt.assert_equal(matches_top_16[:,1], idxs)
print(result)

# %%
import time

def compute_naive_distance_profile(Q, T):
    Q = Q.copy()
    T = T.copy()
    n = len(T)
    m = len(Q)
    naive_distance_profile = np.empty(n - m + 1)

    start = time.time()
    Q = stumpy.core.z_norm(Q)
    for i in range(n - m + 1):
        naive_distance_profile[i] = np.linalg.norm(Q - stumpy.core.z_norm(T[i:i+m]))
    naive_elapsed_time = time.time()-start

    print(f"For n = {n} and m = {m}, the naive algorithm takes {np.round(naive_elapsed_time, 2)}s to compute the distance profile")

    return naive_distance_profile


# %%
naive_distance_profile = compute_naive_distance_profile(np.array(Q_df.values.tolist()), np.array(T_df.values.tolist()))

# %%
start = time.time()
mass_distance_profile = stumpy.mass(Q_df, T_df)
mass_elapsed_time = time.time()-start

print(f"For n = {len(T_df)} and m = {len(Q_df)}, the MASS algorithm takes {np.round(mass_elapsed_time, 2)}s to compute the distance profile")

# %%
result = npt.assert_almost_equal(naive_distance_profile, mass_distance_profile)
print(result)
# %% The distance between the two normalized vector is an interesting indicator.
reduced_dist = Q_z_norm - nn_z_norm
print(abs(max(Q_z_norm - nn_z_norm)))
print(abs(min(Q_z_norm - nn_z_norm)))
print(reduced_dist.mean())
print(pd.DataFrame(reduced_dist).median()[0])
# %%
print(max(naive_distance_profile - mass_distance_profile))
print(min(naive_distance_profile - mass_distance_profile))
# %%
print(max(naive_distance_profile))
print(min(naive_distance_profile))
# %%
print(max(mass_distance_profile))
print(min(mass_distance_profile))
# %%
mass_distance_profile.mean()
# %%
pd.DataFrame(mass_distance_profile).plot()
# %%
pd.DataFrame(naive_distance_profile).plot()

# %%
import random
int(random.uniform(1000, 10000))
# %%
walk_v3 = walk_v3.applymap(lambda x: x + int(random.uniform(1000, 10000)))
walk_v3['fsr-5'].plot()
# %%
