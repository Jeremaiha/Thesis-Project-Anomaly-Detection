import sys, os
import pandas as pd
import glob


from ..ManagerProtocol import ManagerProtocol
# from .Online import *

class MarksDataFrames(Object):

    def __init__(self):
        full_path = os.path.realpath(__file__)
        dataDirectory = os.path.dirname(full_path) + '/v2-10Pushups.csv'
        self._pushups = pd.read_csv(dataDirectory)
        # Put other data which you can take marks out.


    def __del__(self):
        print('Destructor call.')

