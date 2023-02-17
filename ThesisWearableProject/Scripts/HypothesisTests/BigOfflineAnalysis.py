#%% ----------- Quantitative Time Series Data ----------------
from statsmodels.tsa.stattools import adfuller
# Define the hypothesis
null_hypothesis = "The time-series data is stationary."

# Collect time-series data
import pandas as pd

# df = pd.read_csv("v2-rest.csv")
df = pd.read_csv("./04_Office_Walk.csv")
# df = df.loc[46000:61400]
df = df.loc[53000:59400]

# x = df["accelerometer[0]"].rolling(window=100).mean().dropna()
x = df["fsr-4"].rolling(window=500).mean().dropna()
x.plot()

result = adfuller(x, maxlag=2000, regression='c')

# print("ADF Statistic:", result[0])
# print("p-value:", result[1])
# print("Critical Values:")
file_output = ''
file_output += f'ADF statistices : {result[0]}'
file_output += f'p-value : {result[1]}'
file_output += 'Critical values'
for key, value in result[4].items():
    file_output += f'   {key}: {value}'    

with open("result.txt", "w") as file:
    file.write(file_output)

# %%
