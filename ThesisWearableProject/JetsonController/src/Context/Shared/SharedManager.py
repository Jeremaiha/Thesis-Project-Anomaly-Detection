from dask.multiprocessing import get
# from .. import ManagerProtocol
from . import MLManager
from ..ManagerProtocol import ManagerProtocol

class SharedManager(ManagerProtocol):
    mlManager: MLManager

    # Life-Cycle

    def __init__(self):
        print('')
        
    def _start(self):
        print('Begin Shared..')
    
    def _run(self):
        print('Begin Shared..')

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features
    