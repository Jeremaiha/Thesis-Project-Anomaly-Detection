from enum import Enum
import sys
import concurrent.futures
from .ManagerProtocol import *
from Context.Offline.RecorderManager import RecorderManager
from Context.Online.CoreManager import CoreManager
from Context.Shared.NodesManager import NodesManager
from Context.UserInterface.UserInterfaceHandler import UserInterfaceHandler
# from Context.Online.CoreManager import CoreManager
from Context.SandboxStates import SystemState

class ContextHandler(ManagerProtocol):

    def __init__(self):
        print('Setup connection..')
        self._systemState = SystemState.Startup
        print('System State : ' + str(self._systemState))
        self._uiHandler = UserInterfaceHandler()
        self._nodesManager = NodesManager()
        self._recorderManager = RecorderManager()
        self._coreManager = CoreManager()

    def _start(self):        
        didSyncNodes = False
        while didSyncNodes == False:
            self._systemState = SystemState.SyncNodes
            didSyncNodes = self._nodesManager._start()
        print('System State : ' + str(self._systemState))
        self._recorderManager._start()
        self._coreManager._start()
        return True

    def _run(self):
        self._nodesManager._run()
        result = self._nodesManager.get_dict_data()
        self._uiHandler.display_update(self._systemState)
        
        if len(result) > 0:
            print(result)
            with concurrent.futures.ThreadPoolExecutor() as executor:
                self._recorderManager._run(result)                
        with concurrent.futures.ThreadPoolExecutor() as executor:        
            self._coreManager._run(result)
        self._systemState = self._coreManager.current_system_state()
        print('System Current State: ' + str(self._systemState))
        
    def _restart(self):
        print('Context Restart')

    def _stop(self):
        print('stop')

    def __del__(self):
        print('Context Destructor - End')

# End