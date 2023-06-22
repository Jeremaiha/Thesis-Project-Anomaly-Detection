from enum import Enum, IntEnum

##############################
class ExecutionState(IntEnum):
    Debug = 0
    Production = 1

    def Current(): # Assign accordignly
        return ExecutionState.Debug

##############################
class SystemState(Enum):
    Startup = 'startup'
    SyncNodes = 'sync_nodes'
    Unrecognized = 'unrecognized'
    Anomaly = 'anomaly'
    Idle = 'idle'
    Walk = 'walk'
    Jump = 'jump'
    Squat = 'squat'
    Pushup = 'pushup'

    def values():
        return [member.value for member in SystemState]

    def key_by(value):
        for member in SystemState:
            if member.value == value:
                return member
        return None

##############################
class JetsonNanoGPIO(IntEnum):
    buzzer_pin = 7
    blue_led_pin = 12
    red_led_pin = 16
    green_led_pin = 18
    white_led1_pin = 24
    white_led2_pin = 19
##############################
class MasterHardware(str, Enum):
    unrecognized = 'None'
    jetson = 'Jetson-Nano-B01'
    pc = 'Computer'
##############################
class NodesControllers(Enum):
    right_arm = 'Myo'
    left_leg = 'Teensy-3.6'
    left_hand = 'ArduinoUnoR3'
##############################
class TermToSensors(str, Enum):
    Teensy = 'Teensy'
    Myo_Motion = 'MyoMotion'
    Myo_EMG = 'MyoEMG'
    CSVData = 'CSV'  # Make sure this line exists

    
    def values():
        return [member.value for member in TermToSensors]
##############################
class ModelType(str, Enum):
    memory_neural_network = 'LSTM-AE'
    pattern_matching = 'MASS'
    algorithmic = 'SelfMind'

    def values():
        return [member.value for member in ModelType]

##############################