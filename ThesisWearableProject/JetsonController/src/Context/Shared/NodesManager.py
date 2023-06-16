import sys
import concurrent.futures
from ..ManagerProtocol import ManagerProtocol
from ..MyoMicrocontroller.MyoController import MyoRaw
from ..Microcontroller.Microcontroller import Microcontroller
from ..SandboxStates import NodesControllers, TermToSensors
from .SimulatorManager import SimulatorManager

class NodesManager(ManagerProtocol):

    # Life-Cycle    
    _data_by_key = {}

    def __init__(self):
        self.simulator = SimulatorManager()
        # self._microcontroller = Microcontroller()
        self.init_data_dict()

    def _start(self):
        try:
            # self._microcontroller._start()
            # self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
            # self._myo.connect()
            if self.simulator is not None:
                self.simulator._start()
                return True
        except:
            return False

    def _run(self):
        
        self.simulator._run()
        # Retrieve a batch of data sequentially from the CSV file using the simulator
        data_batch = self.simulator.get_next_batch()
        if data_batch is not None:
            self.update_data(key=TermToSensors.CSVData.value, data=data_batch)

        # Teensy -
        try:
            self._microcontroller._run()
            # print('running teensy')
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._microcontroller.request_frame)
                result = future.result()                
                self.update_data(key=TermToSensors.Teensy.value, data=result)
        except:
            pass
        # Myo -
        try:
            self._myo.run(1)
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._myo.request_frame)
                result = future.result()
                if len(result) > 0:
                    data_emg = result[0]
                    data_motion = result[1]
                    self.update_data(key=TermToSensors.Myo_EMG.value, data=data_emg)
                    self.update_data(key=TermToSensors.Myo_Motion.value, data=data_motion)
        except:
            pass

    def _restart(self):
        print('restart')
        self.simulator._restart()
        
    def __del__(self):
        print('Destructor call.')

    # Features
    def get_dict_data(self):
        print('Most recent read of all nodes')
        result = self._data_by_key.copy()
        self.init_data_dict()
        return result

    def init_data_dict(self):
        self._data_by_key = {}
        keys = [TermToSensors.CSVData, TermToSensors.Myo_EMG.value, TermToSensors.Myo_Motion.value, TermToSensors.Teensy.value]
        for key in keys:
            self._data_by_key[key] = None

    def update_data(self, key, data):
        # Handle the data size check differently for different data types
        if isinstance(data, list):
            data_len = len(data)
        elif hasattr(data, 'shape'):  # Numpy arrays and Pandas DataFrames have shape attribute
            data_len = data.shape[0]
        else:
            raise ValueError("Invalid data type. Expected list, Numpy array or Pandas DataFrame.")
        
        if data_len < 1:
            return
        # print('Dict:')
        # print(self._data_by_key)
        try:
            if self._data_by_key[key] == None:
                self._data_by_key[key] = data
        except:
            self._data_by_key[key] = self._data_by_key[key].append(data)
