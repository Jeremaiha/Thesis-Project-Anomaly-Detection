#%%
import pyb, micropython

micropython.alloc_emergency_exception_buf(100)
#%%
import time
from threading import Timer

def print_time():
    print("From print_time", time.time())

def print_some_times():
    print(time.time())
    Timer(5, print_time, ()).start()
    Timer(10, print_time, ()).start()
    time.sleep(11)  # sleep while time-delay events execute
    print(time.time())

# print_some_times()


def record():
    print('Recording')
def activity():
    print('Activity Walk')

def anomaly():
    print('Anomaly Detected')

def set_yellow_led(toggle):
    print('yellow led at state: ' + str(toggle))

def set_red_led(toggle):
    print('red led at state: ' + str(toggle))

def set_buzzer(toggle):
    print('buzzer state: ' + str(toggle))


def display(state):
    # Pick from one of the leds
    if state == 'Activity':
        Timer(1, activity, ()).start()
    elif state == 'Anomaly':
        Timer(1, activity, ()).start()
        time.sleep(5)
    else:
        Timer(1, record, ()).start()
    time.sleep(5)

display('Activity')

class UserInterfaceHandler(object):
    
    def __init__(self):
        self.state = 'Inactive'
        self.timerStart = -1

    def run(self, newState):
        if state == 'Anomaly':
            if self.timerStart == -1:
                self.timerStart = time.time()
                Timer(5, set_red_led, (True)).start()
                Timer(3, set_buzzer, (True)).start()
            elif self.timerStart+5 <= time.time():
                self.timerStart = -1
                Timer(1, set_red_led, (False)).start()
                Timer(1, set_buzzer, (False)).start()
                state = 'Inactive' # clean anomaly
                # update anomaly red led.
        if newState == 'Activity':
            Timer(1, set_yellow_led, (True)).start()
            state = newState
        if newState == 'Anomaly':            
            state = newState
#%%

red = Foo(pyb.Timer(4, freq=1), pyb.LED(1))
green = Foo(pyb.Timer(2, freq=0.8), pyb.LED(2))