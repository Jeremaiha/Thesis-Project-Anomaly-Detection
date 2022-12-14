from ..ManagerProtocol import ManagerProtocol
from .ML_SelfMind import *
from ..SandboxStates import ModelType
from .ML_Models import *


class MLManager(ManagerProtocol):
        
    # Life-Cycle

    def __init__(self):
        print('Machine Learning Manager')
        self._models = dict.fromkeys(ModelType.values())
        self.models[ModelType.SelfMind] = ML_SelfMind()

    def _start(self):
        print('Run ML Manager')

    def _run(self, dask_df):        
        print('run manager')

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features

    def _teensy_detect_activity_self(self, current_frame):
        result = self._SelfMind.scan_stream_activity_walk(current_frame)
        maxWalkScore = result['Activity-Walk'].max()
        print('Walk Score:' + str(maxWalkScore))

    def _teensy_detect_anomaly_self(self, current_frame):
        result = self._SelfMind.scan_stream_hit(current_frame)
        maxHitScore = result['Anomaly-Hit'].max()
        print('Max Hit Score: ' + str(maxHitScore))

    def _myo_detect_activity(self, current_frame):
        pass

# End of ML class
