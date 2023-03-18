
#%%
""" A class for Circular-Queue / Ring Buffer """
class RingBuffer(): 

    def __init__(self, capacity):
        self._capacity = capacity
        self._data = []
        self._current = 0

    """ enqueue an element overwriting the oldest one. """
    def enqueue(self, new_value):
        if self.is_full():
            self._data[self._current] = new_value
            self._current = (self._current+1) % self._capacity
        else:
            self._data.append(new_value)
            if len(self._data) == self._capacity:
                self._current = 0

    def dequeue(self):
        value = self._data[self._current]
        self._current = (self._current-1) % self._capacity
        return value

    """ Return a list of elements from the oldest to the newest. """
    def get_list(self):
        return self._data[self._current:] + self._data[:self._current] if self.is_full() else self._data

    def get_current(self):
        return self._data[self._current]

    def get_at(self, index):
        if index < 0 or index >= self._capacity:
            return None
        return self._data[index]

    def is_full(self):
        return len(self._data) == self._capacity

#%% sample usage
# x = RingBuffer(4)
# x.enqueue([1, 1]); x.enqueue([2, 2]); x.enqueue([3, 3]); x.enqueue([4,4])
# print(x._data,  '|', x.get_list())
# x.enqueue([5,5])
# # x.enqueue(6)
# print (x._data, '|', x.get_list())
# x.enqueue([7, 7]); x.enqueue([8, 8]); x.enqueue([9,9]); x.enqueue([10,10])
# print (x._data,  '|', x.get_list())

# Convertion of DataFrame

circularQueue = dict.fromkeys(['MyoMotion', 'MyoEMG', 'Teensy'], 0)
circularQueue['MyoMotion'] = RingBuffer(150)
circularQueue['MyoEMG'] = RingBuffer(150)
circularQueue['Teensy'] = RingBuffer(2000)

circularQueue['MyoMotion'].enqueue([1,2,3])
circularQueue['MyoMotion'].enqueue([4,5,6])
# print(circularQueue['MyoMotion'].get_list())
print('values: ', circularQueue.values())
####################
from enum import Enum
class Test(str, Enum):
    t1 = 'T1'
    t2 = 'T2'
    t3 = 'T3'

    def values():
        return [member.value for member in Test]

print(Test.values())

import pandas as pd

# Creating a dictionary to store data
data = {'Name':[1, 2, 3, 4 ] , 'Age': [35, 70, 45, 20], 'Name2':[534, 2345, 543, 41 ] , 'Age2': [3123, 11, 21, 33] }
# Creating DataFrame
df = pd.DataFrame(data)
# Converting dataframe to list
li = df.values.tolist()
converted = list(map(lambda row: circularQueue['MyoMotion'].enqueue(row), li))
# Printing list
# print(converted)
print(circularQueue['MyoMotion'].get_list())

df = pd.DataFrame(circularQueue['MyoMotion'].get_list(), columns=['a','b','c','d'])
print(df.head())
# %%
