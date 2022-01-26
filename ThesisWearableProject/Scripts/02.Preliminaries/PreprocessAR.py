#%%
%matplotlib inline
import matplotlib.pyplot as plt
import pandas as pd
# import pandas_datareader as pdr
import seaborn as sns
from statsmodels.tsa.api import acf, graphics, pacf
from statsmodels.tsa.ar_model import AutoReg, ar_select_order
from statsmodels.tsa.arima_process import arma_generate_sample
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.graphics.tsaplots import plot_predict
#%%
sns.set_style("darkgrid")
pd.plotting.register_matplotlib_converters()
# Default figure size
sns.mpl.rc("figure", figsize=(16, 6))
sns.mpl.rc("font", size=14)

#%% load Data
walk_frames = pd.read_csv('./Walk/04_Office_Walk.csv')

obj = walk_frames['fsr-3']
obj.plot()

# %% AR Model
mod = AutoReg(obj, 200, old_names=False)
res = mod.fit()
print(res.summary())

# %%
res = mod.fit(cov_type="HC0")
print(res.summary())

#%%

sel = ar_select_order(obj, 100, old_names=False)
sel.ar_lags
res = sel.model.fit()
print(res.summary())

#%%
fig = res.plot_predict(20000, 60000)

# %%
fig = plt.figure(figsize=(16, 9))
fig = res.plot_diagnostics(fig=fig, lags=2000)
# %% ----------------------------------
sel = ar_select_order(obj, 13, "bic", glob=True, old_names=False)
sel.ar_lags
res_glob = sel.model.fit()
print(res.summary())

#%%
res_ar5 = AutoReg(obj, 2000, old_names=False).fit()
start = 30000
end = 32000
predictions = pd.DataFrame(
    {
        "AR(5)": res_ar5.predict(start=start, end=end),
        "AR(13)": res.predict(start=start, end=end),
        "Restr. AR(13)": res_glob.predict(start=start, end=end),
    }
)
_, ax = plt.subplots()
ax = predictions.plot(ax=ax)

#%% ------------------------
nobs = 2000
arma_mod = ARIMA(obj, order=(2, 2, 2), trend='n')
arma_res = arma_mod.fit()

print(arma_res.summary())
# %%

fig, ax = plt.subplots(figsize=(10, 8))
fig = plot_predict(arma_res, start=10000, end=60000, ax=ax)
legend = ax.legend(loc="upper left")


# %%
