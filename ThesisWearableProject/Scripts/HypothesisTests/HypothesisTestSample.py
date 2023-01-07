#%%
# -------------- Quantitative Serial Data -----------------

# Define the hypothesis
null_hypothesis = "There is no difference between the means of the two groups."

# Collect data
group_1 = [1, 2, 3, 4, 5]
group_2 = [2, 3, 4, 5, 6]

# Determine the appropriate statistical test
from scipy import stats
t_statistic, p_value = stats.ttest_ind(group_1, group_2)

# Set the significance level
alpha = 0.05

# Make a decision about the null hypothesis
if p_value < alpha:
    print("Reject the null hypothesis.")
else:
    print("Fail to reject the null hypothesis.")

#%%
# ----------- Quantitative Time Series Data ----------------

# Define the hypothesis
null_hypothesis = "The time-series data is stationary."

# Collect time-series data
import pandas as pd

df = pd.read_csv("/v2-rest.csv")
x = df["piezo"]

# Determine the appropriate statistical test
from statsmodels.tsa.stattools import adfuller
adf_statistic, p_value, _, _, _, _ = adfuller(x)

# Set the significance level
alpha = 0.05

# Make a decision about the null hypothesis
if p_value < alpha:
    print("Reject the null hypothesis.")
else:
    print("Fail to reject the null hypothesis.")

# %%
