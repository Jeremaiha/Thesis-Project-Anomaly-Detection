import abc
import platform
from ..SandboxStates import SystemState, MasterHardware

import os
if os.name.__contains__('Linux'):
    import RPi.GPIO as GPIO



class UserInterfaceHandler(abc.ABC):

    def __init__(self):
        self._state = None
        self._masterHardware = MasterHardware.unrecognized
        self.timerStart = -1
        self._set_hardware_ui()

    def display_update(self, newState):
        if self._state != newState:
            if self._masterHardware == MasterHardware.jetson:
                self.display_off()
                if newState == SystemState.Startup or newState == SystemState.SyncNodes:
                    self._set_output_state(JetsonNanoGPIO.white_led1_pin, True)
                elif newState == SystemState.Walk:
                    self._set_output_state(JetsonNanoGPIO.green_led_pin, True)
                elif newState == SystemState.Idle:
                    self._set_output_state(JetsonNanoGPIO.blue_led_pin, True)
                elif newState == SystemState.Squat:
                    self.gio,t_output_state(JetsonNanoGPIO.white_led2_pin, True)                
                
                elif newState == SystemState.Anomaly:
                    self._set_output_state(JetsonNanoGPIO.red_led_pin, True)
                    self._set_output_state(JetsonNanoGPIO.buzzer_pin, True)
            self._state = newState

    def __del__(self):
        pass

    # Features

    def _set_hardware_ui(self):
        print(platform.system())

        if platform.system().__contains__('Darwin'):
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
        

    def _set_output_state(self, led_pin, state):
        if self._masterHardware == MasterHardware.jetson:
            GPIO.output(led_pin, GPIO.HIGH if state else GPIO.LOW)