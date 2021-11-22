from dask.multiprocessing import get
from ..ManagerProtocol import ManagerProtocol
from dask.distributed import Future
from .PreprocessGlobals import *

class PreprocessManager(ManagerProtocol):
    
    # Life-Cycle

    def __init__(self, client):
        print('Preprocess')
        self._client = client

    def _start(self):
        print('')
        # self.run()
        
    def _run(self, futureInput):
        print('run preprocess')
        futurePreprocess = self._client.submit(preprocess, futureInput)
        return futurePreprocess

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    # def getFutures(self) -> Future:
    #     futurePreprocess = self._client.submit(preprocess, )
    #     return 

    def requestTaskGraph(self) -> dict:
        dsk_result = {}

        return dsk_result