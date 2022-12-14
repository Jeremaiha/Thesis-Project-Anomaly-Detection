import sys
import concurrent.futures
from ..ManagerProtocol import ManagerProtocol
from ..MyoMicrocontroller.MyoController import MyoRaw
from ..Microcontroller.Microcontroller import Microcontroller
from ..SandboxStates import NodesControllers, TermToSensors

class NodesManager(ManagerProtocol):

    # Life-Cycle    
    _data_by_key = {}

    def __init__(self):
        self._microcontroller = Microcontroller()
        self._frame_teensy = []
        self._frame_myo = []
        self.init_data_dict()
        
    def _start(self):
        try:
            # self._microcontroller._start()
            self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
            self._myo.connect()
            return True
        except:
            return False

    def _run(self):        
        # Teensy -
        try:
            self._microcontroller._run()
            # print('running teensy')
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._microcontroller.requestFrame)
                return_value = future.result()                
                # print('Tail:', return_value)
                self._frame_teensy = return_value
                self.update_data(key=TermToSensors.Teensy.value, data=return_value)
        except:
            print('Teensy exception')
            pass
        # Myo -
        try:
            self._myo.run(1)
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._myo.requestFrame)
                result = future.result()
                if len(result) > 0:
                    data_emg = result[0]
                    data_motion = result[1]
                    self.update_data(key=TermToSensors.Myo_EMG.value, data=data_emg)
                    self.update_data(key=TermToSensors.Myo_Motion.value, data=data_motion)
        except:
            print('Myo exception')
            pass

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    def getDictOfData(self):
        print('Most recent read of all nodes')
        result = self._data_by_key.copy()
        self.init_data_dict()
        return result

    def init_data_dict(self):
        self._data_by_key = {}
        keys = [TermToSensors.Myo_EMG.value, TermToSensors.Myo_Motion.value, TermToSensors.Teensy.value]
        for key in keys:
            self._data_by_key[key] = None

    def update_data(self, key, data):
        if data.shape[0] < 1:
            return
        # print('Dict:')
        # print(self._data_by_key)
        try:
            if self._data_by_key[key] == None:
                self._data_by_key[key] = data
        except:
            self._data_by_key[key] = self._data_by_key[key].append(data)
