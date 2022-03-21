import sys
from dask.multiprocessing import get
# from .. import ManagerProtocol
from . import MLManager
from ..ManagerProtocol import ManagerProtocol
from ..MyoMicrocontroller.myo_raw import MyoRaw
from ..Microcontroller.Microcontroller import Microcontroller
import concurrent.futures


class SharedManager(ManagerProtocol):
    mlManager: MLManager


    # Life-Cycle

    def __init__(self):
        print('')
        # self._microcontroller = Microcontroller()
        self._frame_teensy = []
        self._frame_myo = []

    def _start(self):
        print('Begin Shared..')
        # self._microcontroller._start()
        self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
        self._myo.connect()

    def _run(self):
        print('Begin Shared..')
        # self._microcontroller._run()
        
        # Teensy -
        # with concurrent.futures.ThreadPoolExecutor() as executor:
        #     future = executor.submit(self._microcontroller.requestFrame)
        #     return_value = future.result()
        #     print('Tail:')
        #     print(return_value)
        #     self._frame_teensy = return_value
        # Myo -
        self._myo.run(1)
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(self._myo.requestFrame)
            result = future.result()
            if len(result) > 0:
                data_emg = result[0]
                data_motion = result[1]
                print('Tail - data emg:')
                print(data_motion)

            # return_value[0]
            

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    def getData(self):
        print('frames received')
        return self._frame_teensy