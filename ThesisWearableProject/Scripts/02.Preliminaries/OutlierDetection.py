#%%
import scipy.stats as stats
import pandas as pd
import numpy as np


#%%
# data = pd.read_csv('./Walk/Walk_Slow_Clear_Surface_No_Steep.csv')
data = pd.read_csv('./Walk/test-data.csv')
data['fsr[1]'].plot()
data['fsr[1]'].rolling(window=1000).mean().plot()
data = data.rolling(window=20).mean().dropna()
#%%
def grubbs_stat(y):
    std_dev = np.std(y)
    avg_y = np.mean(y)
    abs_val_minus_avg = abs(y - avg_y)
    max_of_deviations = max(abs_val_minus_avg)
    max_ind = np.argmax(abs_val_minus_avg)
    Gcal = max_of_deviations/ std_dev
    print("Grubbs Statistics Value : {}".format(Gcal))
    return Gcal, max_ind

def calculate_critical_value(size, alpha):
    t_dist = stats.t.ppf(1 - alpha / (2 * size), size - 2)
    numerator = (size - 1) * np.sqrt(np.square(t_dist))
    denominator = np.sqrt(size) * np.sqrt(size - 2 + np.square(t_dist))
    critical_value = numerator / denominator
    print("Grubbs Critical Value: {}".format(critical_value))
    return critical_value

def check_G_values(Gs, Gc, inp, max_index):
    if Gs > Gc:
        print('{} is an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))
    else:
        print('{} is not an outlier. G > G-critical: {:.4f} > {:.4f} \n'.format(inp[max_index], Gs, Gc))

def ESD_Test(input_series, alpha, max_outliers):
    result_data = input_series.to_numpy()
    for iterations in range(max_outliers):
        Gcritical = calculate_critical_value(len(input_series), alpha)
        Gstat, max_index = grubbs_stat(input_series)
        check_G_values(Gstat, Gcritical, input_series, max_index)
        print('check - ')
        result_data = np.delete(result_data, max_index)
        print('check - ')
        return max_index

#%%
frame = data.copy()
frame = data.iloc[40000:60000].copy()
frame['fsr[1]'].plot()
frame = frame.reset_index()

print(ESD_Test(frame['fsr[1]'], 0.05, 1))

# %%
data['fsr[1]'].iloc[56350:57375].plot()
# %%
