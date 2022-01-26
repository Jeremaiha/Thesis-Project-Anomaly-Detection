
#%%

class Car():
    
    def __init__(self):
        print('')

    def remove_driver(self):
        print('')

def has_driver(car, driver_name): # Car car
    temp = car.copy()
    
    try:
        temp.remove_driver()
        return True
    except:
        return False

class CarFleet():

    def __init__(self, cars, drivers):

        self.__cars = cars
        self.__drivers = drivers

        copyCar = Car()

        for car in cars:
            has_all_drivers = False
            for driver in drivers:
                if has_driver(car, driver):
                    has_all_drivers = True
                raise Exception(f"'Car number {car.__num} ...'")
                
        copyCar

#%%
import pandas as pd
import numpy as np
temp = pd.DataFrame(columns={'A', 'B'})

data_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[]})
data_motion = pd.DataFrame({'acc-x':[], 'acc-y':[],'acc-z':[],'gyr-x':[],'gyr-y':[],'gyr-z':[],'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[]})
# %%
data_emg.head()
#%%
data_motion.head()
# %%
df1 = data_emg
df2 = data_motion
#%%
data_emg = pd.DataFrame(np.insert(data_emg.values, len(data_emg.index), values=[1, 3, 6,0, 1, 4,0, 1], axis=0))
data_motion = pd.DataFrame(np.insert(data_motion.values, len(data_motion.index), values=[2,0, 1, 4,0, 1, 4,0, 1, 4], axis=0))

#define column names of DataFrame
#%%
df1.columns = data_emg.columns# %%
df2.columns = data_motion.columns# %%

#%%
data_motion.head()
# %%
data_emg.head()
# %%
data_emg = pd.DataFrame({'emg-1':[],'emg-2':[],'emg-3':[],'emg-4':[],'emg-5':[],'emg-6':[],'emg-7':[],'emg-8':[]})
data_motion = pd.DataFrame({'acc-x':[], 'acc-y':[],'acc-z':[],'gyr-x':[],'gyr-y':[],'gyr-z':[],'qut-1':[],'quat-i':[],'quat-j':[],'quat-k':[]})
# %%
import threading

def receive():
    print('test thread')
    return 10

thread = threading.Thread(target=receive)
result = thread.start()
print(result)
# %%

class ThreadWithReturnValue(threading.Thread):
    def __init__(self, *init_args, **init_kwargs):
        threading.Thread.__init__(self, *init_args, **init_kwargs)
        self._return = None
    def run(self):
        self._return = self._target(*self._args, **self._kwargs)
    def join(self):
        threading.Thread.join(self)
        return self._return

th = ThreadWithReturnValue(target=receive)
th.start()
response = th.join()
print(response)

# %%
import concurrent.futures
count = 0
def foo(bar):
    global count
    print('hello {}'.format(bar))
    count += 1
    return count

while (True):
    print('clock')

    with concurrent.futures.ThreadPoolExecutor() as executor:
        future = executor.submit(foo, 'world!')
        return_value = future.result()
        if (return_value%5==0):
            print(return_value)
# %%
