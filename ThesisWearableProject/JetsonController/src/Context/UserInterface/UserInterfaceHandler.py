import abc
from ..ContextHandler.ContextHandler import SystemState
import platform

# Hardware Pins
class JetsonNanoGPIO(Enum):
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
                if newState == SystemState.startup or newState == SystemState.SyncNodes:
                    set_output_state(JetsonNanoGPIO.blue_led_pin, True)
                if newState == SystemState.Walk or newState == SystemState.Idle or newState == SystemState.Jump or newState == SystemState.Squat:
                    set_output_state(JetsonNanoGPIO.green_led_pin, True)
                if newState == SystemState.Anomaly:
                    set_output_state(JetsonNanoGPIO.red_led_pin, True)
                    set_output_state(JetsonNanoGPIO.buzzer_pin, True)
            self._state = newState

        # Old
        if state == 'Anomaly':
            self.turn_off_leds()
            if self.timerStart == -1:
                self.timerStart = time.time()
                Timer(5, set_led_state, (red_led_pin, True)).start()
                Timer(3, set_buzzer, (buzzer_red_pin, True)).start()
            elif self.timerStart+5 <= time.time():
                self.timerStart = -1
                Timer(1, set_red_led, (red_led_pin, False)).start()
                Timer(1, set_buzzer, (buzzer_led_pin, False)).start()
                state = 'Inactive' # clean anomaly
                # update anomaly red led.
        if newState == 'Activity':
            Timer(1, set_yellow_led, (yellow_led_pin, True)).start()
            state = newState
        if newState == 'Anomaly':            
            state = newState

    def __del__(self):
        pass

    # Features

    def set_hardware_ui(self):
        if platform.system() == 'Darwin':
            self._masterHardware = MasterHardware.pc
        elif platform.system() == 'Jetson':
            self._masterHardware = MasterHardware.jetson
            GPIO.setmode(GPIO.BOARD)
            GPIO.setup(red_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(white_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(blue_led_pin, GPIO.OUT, initial=GPIO.LOW)
            GPIO.setup(buzzer_pin, GPIO.OUT, initial=GPIO.LOW)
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