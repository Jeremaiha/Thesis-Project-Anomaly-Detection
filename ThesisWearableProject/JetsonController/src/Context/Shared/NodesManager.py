import sys
from dask.multiprocessing import get
# from .. import ManagerProtocol
from ..ManagerProtocol import ManagerProtocol
from ..MyoMicrocontroller.MyoController import MyoRaw
from ..Microcontroller.Microcontroller import Microcontroller
import concurrent.futures


class NodesManager(ManagerProtocol):

    # Life-Cycle
    _Myo_Arm_R_emg_Key = 'Myo-Arm-R-emg'
    _Myo_Arm_R_motion_Key = 'Myo-Arm-R-motion'
    _Pants_Limb_R_Key = 'Teensy-Limb-R'
    _data_by_key = {}

    def __init__(self):
        self._microcontroller = Microcontroller()
        self._frame_teensy = []
        self._frame_myo = []
        self.init_data_dict()
        self._frame_keys = ['Myo-DF', 'Microcontroller-DF']
        
    def _start(self):
        try:
            self._microcontroller._start()
            #self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
            #self._myo.connect()
            return True
        except:
            return False

    def _run(self):
        print('Begin Shared..')
        
        # Teensy -
        try:
            self._microcontroller._run()
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(self._microcontroller.requestFrame)
                return_value = future.result()
                print('Tail:')
                print(return_value)
                self._frame_teensy = return_value
                self.update_data(key=self._Pants_Limb_R_Key, data=return_value)
        except:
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
                    print('Tail - data emg:')
                    print(data_motion)
                    self.update_data(key=self._Myo_Arm_R_emg_Key, data=data_emg)
                    self.update_data(key=self._Myo_Arm_R_motion_Key, data=data_motion)
                # return_value[0]
        except:
            pass        

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    def getDictOfData(self):
        print('Most recent read of all nodes')
        data_by_key = self._data_by_key.copy()
        self._data_by_key = {}
        self.init_data_dict()
        return data_by_key

    def init_data_dict(self):
        keys = [self._Myo_Arm_R_emg_Key, self._Myo_Arm_R_motion_Key, self._Pants_Limb_R_Key]
        for key in keys:
            self._data_by_key[key] = None

    def update_data(self, key, data):
        if data.shape[0] < 1:
            return
        print('Dict:')
        print(self._data_by_key)
        try:
            if self._data_by_key[key] == None:
                self._data_by_key[key] = data
        except:
            self._data_by_key[key] = self._data_by_key[key].append(data)

    def getData(self):
        print('frames received')
        return self._frame_teensy