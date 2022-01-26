from enum import Enum
import sys
import dask
from dask.distributed import Client
from dask import delayed
from dask.multiprocessing import get
from .ManagerProtocol import *
from Context.Offline.OfflineManager import OfflineManager
from Context.Shared.SharedManager import SharedManager
from Context.UserInterface.UserInterfaceHandler import UserInterfaceHandler


class SystemOperabilityContext(Enum):
    Offline = 0 # Exe.
    Online = 1  # Executes Real-time data for detection mechanism.

class EventClassificationNormal(Enum):
    Idle = 'idle'
    Walk = 'walk'
    Jog = 'jog'
    Climb_Stairs = 'stairs-climb'

class EventClassificationAnomalyDetection(Enum):
    Fall = 'fall' # a Frame for fall in idle
    Fall_Walk = 1 #

class ContextHandler(ManagerProtocol):

    def __init__(self):
        print('Setup connection..')
        self._client = Client(n_workers=4, timeout="5s")
        # self._uiHandler = UserInterfaceHandler()
        self._sharedManager = SharedManager()
        # self._offlineManager = OfflineManager(self._client)

    def _start(self):
        print('Context Start')
        self._sharedManager._start()
        # self._myo = MyoRaw(sys.argv[1] if len(sys.argv) >= 2 else None)
        # self._myo.connect()
        # self._offlineManager = OfflineManager(self._client)
        # self._offlineManager._start()

    def _run(self):
        print('Context run..')
        self._sharedManager._run()
        result = self._sharedManager.getData()
        print('Result: ' + result)
        # self._myo.run(1)
        # value = self._myo.getMyoData()
        # if value is not None:
        #     print(value[0].head())
        # contextFuture = self._client.submit(processGlobal)
        # print(contextFuture.result())

    def _restart(self):
        print('Context Restart')
        self._client.restart()

    def _stop(self):
        self._client.close()

    def __del__(self):
        print('Context Destructor - End')
        # self._client.shutdown()
    

    # def getPortPrefixByPlatform():
    #     return 'ttyACM' if platform.system() == 'Linux' else 'cu.usbmodem'
    #     # return 'ttyACM' if IS_SoM else 'cu.usbmodem'

    # def find_teensy(serial_number = None, baud_rate=9600, timeout=3):
    #     ports = list(serial.tools.list_ports.comports())
        
    #     if serial_number == None:
    #         for port in ports:
    #             if str.__contains__(str(port.device), getPortPrefixByPlatform()):
    #                 return serial.Serial(port.device)
    #         raise IOError("Could not find any USB - is it plugged in?")

    #     for port in ports:
    #         if str.__contains__(str(port.device), serial_number):
    #             return serial.Serial(port.device)
    #     raise IOError("Could not find an Teensy 3.6 - is it plugged in?")

    #     targetController = find_teensy(baud_rate=115200, timeout = 3)


# End