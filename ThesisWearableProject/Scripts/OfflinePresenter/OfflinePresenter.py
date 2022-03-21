#%%
import matplotlib.pyplot as plt
import pandas as pd

#%%
# creating plotting data
xaxis =[1, 4, 9, 16, 25, 36, 49, 64, 81, 100]
yaxis =[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
  
data = {'Name':['Tom', 'nick', 'krish', 'jack'],
        'Age':[20, 21, 19, 18]}
 
import numpy as np


# Create DataFrame
df = pd.DataFrame(data)
 

# plotting 
# plt.plot(xaxis, yaxis)
# plt.xlabel("X")
# plt.ylabel("Y")
  
plt.plot(df['Age'])

# saving the file.Make sure you 
# use savefig() before show().
plt.savefig("squares.png")

#%%
plt.show()

#%%
cache_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[]})            
_cache_motion = pd.DataFrame({'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[],'gyr-x':[],'gyr-y':[],'gyr-z':[], 'acc-x':[], 'acc-y':[],'acc-z':[]})
# %%
cache_emg.head()

#%%
df = df[0:0]# %%

# %%
df.head()
# %%
