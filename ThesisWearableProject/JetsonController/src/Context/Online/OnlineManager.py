
import sys, os
import pandas as pd
import glob

import dask
import dask.dataframe as dd
from dask.multiprocessing import get
from ..Shared import SharedManager
from ..Shared.MLManager import *
from ..Shared.PreprocessManager import *
from ..ManagerProtocol import ManagerProtocol
from .Online import *
from dask.distributed import fire_and_forget



class OnlineManager(ManagerProtocol):

    # Life-Cycle

    def __init__(self):
        print('')

    def _start(self):
        print('start')

    def _run(self):
        print('run')

    def _restart(self):
        print('restart')

    def __del__(self):
        print('Destructor call.')

    # Features