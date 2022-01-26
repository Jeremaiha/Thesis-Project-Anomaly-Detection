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
        self._microcontroller = Microcontroller()

    def _start(self):
        print('Begin Shared..')
        self._microcontroller._start()
        # self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
        # self._myo.connect()

    def _run(self):
        print('Begin Shared..')
        # Need to test
        # with concurrent.futures.ThreadPoolExecutor() as executor:
        #         future = executor.submit(self._myo.run)
        #         return_value = future.result()
        # self._myo.run(1)



    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    
    def getData(self):
        print('frames received')
        return 'result'