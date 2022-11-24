from enum import IntEnum, Enum
import abc
import platform
import RPi.GPIO as GPIO
from ..SandboxStates import SystemState

# class SystemState(Enum):
#     Startup = 'startup'
#     SyncNodes = 'sync_nodes'
#     Anomaly = 'anomaly'
#     Idle = 'idle'
#     Walk = 'walk'
#     Jump = 'jump'
#     Squat = 'squat'


# Hardware Pins
class JetsonNanoGPIO(IntEnum):
    buzzer_pin = 7
    blue_led_pin = 12
    red_led_pin = 16
    green_led_pin = 18

class MasterHardware(Enum):
    unrecognized = 'None'
    jetson = 'Jetson-Nano-B01'
    pc = 'computer'

class UserInterfaceHandler(abc.ABC):

    def __init__(self):
        self._state = None
        self._masterHardware = MasterHardware.unrecognized
        self.timerStart = -1
        self.set_hardware_ui()

    def update(self, newState):
        if self._state != newState:
            if self._masterHardware == MasterHardware.jetson:
                self.display_off()
                if newState == SystemState.Startup or newState == SystemState.SyncNodes:
                    self.set_output_state(JetsonNanoGPIO.blue_led_pin, True)
                if newState == SystemState.Walk or newState == SystemState.Idle or newState == SystemState.Jump or newState == SystemState.Squat:
                    self.set_output_state(JetsonNanoGPIO.green_led_pin, True)
                if newState == SystemState.Anomaly:
                    self.set_output_state(JetsonNanoGPIO.red_led_pin, True)
                    self.set_output_state(JetsonNanoGPIO.buzzer_pin, True)
            self._state = newState
        return

    def __del__(self):
        pass

    # Features

    def set_hardware_ui(self):
        print(platform.system())
        GPIO.setmode(GPIO.BOARD)
        GPIO.setup(JetsonNanoGPIO.red_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(JetsonNanoGPIO.green_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(JetsonNanoGPIO.blue_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(JetsonNanoGPIO.buzzer_pin, GPIO.OUT, initial=GPIO.LOW)
        self._masterHardware = MasterHardware.jetson

        return
        if platform.system() == 'Darwin':
            self._masterHardware = MasterHardware.pc
        elif platform.system().__contains__('Linux'):
            self._masterHardware = MasterHardware.jetson
            GPIO.setmode(GPIO.BOARD)
            GPIO.setup(JetsonNanoGPIO.red_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(JetsonNanoGPIO.green_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(JetsonNanoGPIO.blue_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(JetsonNanoGPIO.buzzer_pin, GPIO.OUT, initial=GPIO.LOW)
        else:
            self._masterHardware = MasterHardware.unrecognized

    def display_off(self):
        if self._masterHardware == MasterHardware.jetson:
            GPIO.output(JetsonNanoGPIO.green_led_pin, GPIO.LOW)
            GPIO.output(JetsonNanoGPIO.red_led_pin, GPIO.LOW)
            GPIO.output(JetsonNanoGPIO.blue_led_pin, GPIO.LOW)
            GPIO.output(JetsonNanoGPIO.buzzer_pin, GPIO.LOW)
        

    def set_output_state(self, led_pin, state):
        if self._masterHardware == MasterHardware.jetson:
            GPIO.output(led_pin, GPIO.HIGH if state else GPIO.LOW)