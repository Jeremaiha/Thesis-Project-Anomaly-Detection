from enum import Enum
import sys
from .ManagerProtocol import *
from Context.Offline.OfflineManager import OfflineManager
from Context.Online.OnlineManager import OnlineManager
from Context.Shared.NodesManager import NodesManager
from Context.UserInterface.UserInterfaceHandler import UserInterfaceHandler
# from Context.Online.OnlineManager import OnlineManager

class SystemState(Enum):
    Startup = 'startup'
    SyncNodes = 'sync_nodes'
    Anomaly = 'anomaly'
    Idle = 'idle'
    Walk = 'walk'
    Jump = 'jump'
    Squat = 'squat'

class ContextHandler(ManagerProtocol):

    def __init__(self):
        print('Setup connection..')
        self._systemState = SystemState.Startup
        print('System State : ' + str(self._systemState))
        # self._uiHandler = UserInterfaceHandler()
        self._NodesManager = NodesManager()

    def _start(self):        
        didSyncNodes = False
        while didSyncNodes == False:
            self._systemState = SystemState.SyncNodes
            didSyncNodes = self._NodesManager._start()
        print('System State : ' + str(self._systemState))
        return True

    def _run(self):
        # result = self._NodesManager.getData()
        result = self._NodesManager.getDictOfData()
        if len(result) > 0:
            self._offlineManager._run(result)
            # self._onlineManager._run(result)
        
        print('Result:')
        print(result)

        if self._onlineManager.getResource():
            # Found anomalous event
            # self._uiHandler.run('Anomaly')
            print('Anomaly detected')
        else:
            # self._uiHandler.run('Activity')
            print('Activity detected')
        
    def _restart(self):
        print('Context Restart')

    def _stop(self):
        print('stop')

    def __del__(self):
        print('Context Destructor - End')
        # self._client.shutdown()

# End