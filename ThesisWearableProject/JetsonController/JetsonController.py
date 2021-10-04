#%%
import serial
import time
# import matplotlib.pyplot as plt

#%%

arduino1 = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
arduino2 = serial.Serial('/dev/ttyACM1', 115200, timeout=1)
# time.sleep(2)

# data = []
# for i in range(50):
#     line = arduino.readline()
#     if line:
#         string = line.decode()
#         num = int(string)
#         print(num)
#         data.append(num)
# arduino.close()

# plt.plot(data)
# plt.xlabel('Time')
# plt.ylabel('Piezo')
# plt.show()

while True:
    try:
        data1 = arduino1.readline()
        if data1:
            print(data1)
            # print("Hi, Arduino x")
        data2 = arduino2.readline()
        if data2:
            print(data2)
    except:
        arduino1.close()
        arduino2.close()

# %% test
