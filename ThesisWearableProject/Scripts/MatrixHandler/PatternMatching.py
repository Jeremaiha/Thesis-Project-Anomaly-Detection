#%%
import pandas as pd
import stumpy
import numpy as np
import numpy.testing as npt
import seaborn as sns

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import expon
plt.style.use('https://raw.githubusercontent.com/TDAmeritrade/stumpy/main/docs/stumpy.mplstyle')


%matplotlib inline
%config InlineBackend.figure_format='retina'

sns.set(style='whitegrid', palette='muted', font_scale=1.2)

HAPPY_COLORS_PALETTE = ["#01BEFE", "#FFDD00", "#FF7D00", "#FF006D", "#ADFF02", "#8F00FF"]

sns.set_palette(sns.color_palette(HAPPY_COLORS_PALETTE))

# rcParams['figure.figsize'] = 12, 8
#%%
# shot_df = pd.read_csv('./exp4_shot1_target3_2k_shots.csv')
# walk_df = pd.read_csv('./walk-v3-bag-20RightSteps_III_fast-walk.csv')

# shot_df = shot_df.rolling(window=1000).mean()
# walk_df = walk_df.rolling(window=1000).mean()

pushups_df = pd.read_csv('./test-v2-10Pushups.csv')
noise_df = pd.read_csv('./office-walk-special.csv')
# walk_with_hit_df = pd.read_csv('./v2-walkWithHit_20thSecond.csv')

pushups_df = pushups_df.iloc[2000:36000].rolling(window=250).mean().dropna()
pushups_df['fsr-2'].plot()
# walk_with_hit_df['fsr-5'].iloc[5000:38000].rolling(window=2000).mean().plot()
#%%
noise_df['fsr-3'].iloc[2000:3700].plot()

#%%
# Q_df = walk_df['fsr-7'].iloc[4000:8000]
# Q_df = shot_df['fsr-7'].iloc[42000:50000
# Q_df = noise_df['fsr-3'].iloc[2000:4250].astype('float')
Q_df = pushups_df['fsr-2'].iloc[8050:11250]
Q_df.plot()
# shot_df = shot_df.iloc[2000:82000]
# walk_df = walk_df.iloc[8000:31000]

# # %%
# shot_df['fsr-7'].plot()
# walk_df['fsr-7'].plot()

# %%
# T_df = pd.read_csv("https://zenodo.org/record/4276393/files/Fast_Pattern_Searching_robot_dog.csv?download=1")
# T_df = shot_df['fsr-7'].iloc[44000:72000]
# T_df = pushups_df['fsr-5'].iloc[1000:].rolling(window=250).mean().dropna()
T_df = pushups_df['fsr-5'].iloc[11000:15000]
# T_df = noise_df['fsr-3'].iloc[7000:11000].astype('float')
T_df.plot()

#%%
# Q_df = pd.read_csv("https://zenodo.org/record/4276880/files/carpet_query.csv?download=1")

plt.suptitle('Pattern or Query Subsequence, Q_df', fontsize='30')
plt.xlabel('Time', fontsize ='20')
plt.ylabel('Acceleration', fontsize='20')
plt.plot(Q_df, lw=2, color="C1")  # Walking on cement
plt.show()

# %%
distance_profile = stumpy.mass(Q_df, T_df)
# %%
idx = np.argmin(distance_profile)

print(f"The nearest neighbor to `Q_df` is located at index {idx} in `T_df`")

#%%
# Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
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
k = 2
idxs = np.argpartition(distance_profile, k)[:k]
idxs = idxs[np.argsort(distance_profile[idxs])]
# %%
matches = stumpy.match(Q_df, T_df)
# Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
Q_z_norm = stumpy.core.z_norm(Q_df.values)

plt.suptitle('Comparing The Query To All Matches (Default max_distance)', fontsize='30')
plt.xlabel('Time', fontsize ='20')
plt.ylabel('Acceleration', fontsize='20')
for match_distance, match_idx in matches:
    match_z_norm = stumpy.core.z_norm(T_df.values[match_idx:match_idx+len(Q_df)])
    plt.plot(match_z_norm, lw=2)
plt.plot(Q_z_norm, lw=4, color="black", label="Query Subsequence, Q_df")
plt.legend()
plt.show()
# %%


matches_improved_max_distance = stumpy.match(Q_df, T_df, max_distance=lambda D: max(np.mean(D) - 4 * np.std(D), np.min(D)))

# Since MASS computes z-normalized Euclidean distances, we should z-normalize our subsequences before plotting
Q_z_norm = stumpy.core.z_norm(Q_df.values)

plt.suptitle('Comparing The Query To All Matches (Improved max_distance)', fontsize='30')
plt.xlabel('Time', fontsize ='20')
plt.ylabel('Acceleration', fontsize='20')
for match_distance, match_idx in matches_improved_max_distance:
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

stumpy.config.STUMPY_EXCL_ZONE_DENOM = 4 # Reset the denominator to its default value

# %%
result = npt.assert_equal(matches_top_16[:,1], idxs)
print(result)
# %% -------------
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
# Q_random = np.random.rand(100)
# T_random = np.random.rand(1_000_000)

naive_distance_profile = compute_naive_distance_profile(np.array(Q_df.values.tolist()), np.array(T_df.values.tolist()))

# %%
start = time.time()
mass_distance_profile = stumpy.mass(Q_df, T_df)
mass_elapsed_time = time.time()-start

print(f"For n = {len(T_random)} and m = {len(Q_random)}, the MASS algorithm takes {np.round(mass_elapsed_time, 2)}s to compute the distance profile")

# %%
result = npt.assert_almost_equal(naive_distance_profile, mass_distance_profile)
print(result)
# %% The distance between the two normalized vector is an interesting indicator.
reduced_dist = Q_z_norm - nn_z_norm
print(max(Q_z_norm - nn_z_norm))
print(min(Q_z_norm - nn_z_norm))
print(reduced_dist.mean())
print(pd.DataFrame(reduced_dist).median()[0])
# %%
print(max(naive_distance_profile - mass_distance_profile))
print(min(naive_distance_profile - mass_distance_profile))
# %%
print(max(naive_distance_profile))
print(min(naive_distance_profile))
# %%
max(mass_distance_profile)
# %%
x = np.arange(0, 100, 0.01)
y = 1 - expon.cdf(x, 0, 20)
plt.plot(x, y)
# %%
