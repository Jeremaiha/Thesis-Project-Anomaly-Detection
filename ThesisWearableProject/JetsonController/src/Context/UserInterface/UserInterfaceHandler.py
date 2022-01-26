import abc

# Hardware Pins
red_led_pin = 12
yellow_led_pin = 16
green_led_pin = 18
buzzer_pin = 7


class UserInterfaceHandler(abc.ABC):

    def __init__(self):
        self.state = 'Inactive'
        self.timerStart = -1
        GPIO.setmode(GPIO.BOARD)  # BOARD pin-numbering scheme
        GPIO.setup(red_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(white_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(blue_led_pin, GPIO.OUT, initial=GPIO.LOW)
        GPIO.setup(buzzer_pin, GPIO.OUT, initial=GPIO.LOW)

    def run(self, newState):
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

    def turn_off_leds(self):
        GPIO.output(green_led_pin, GPIO.LOW)
        GPIO.output(yellow_led_pin, GPIO.LOW)
        GPIO.output(red_led_pin, GPIO.LOW)

    def set_led_state(self, led_pin, state):
        GPIO.output(led_pin, GPIO.HIGH if state else GPIO.LOW)