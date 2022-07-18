from ..ManagerProtocol import ManagerProtocol

from dask.distributed import Future
from .ML_SelfModel import *

# Start of global methods


class MLManager(ManagerProtocol):
        
    # Life-Cycle

    def __init__(self):
        print('Machine Learning Manager')
        self._selfModel = ML_SelfModel()
        # self._client = client
        # model = RecurrentAutoencoder(seq_len, n_features, 128)
        # model = model.to(device)
        
    def _start(self):
        print('Run ML Manager')

    def _run(self, dask_df):
        # futures = self.getFutureTasks()
        print('run manager')
        # futureML = self._client.submit(searchMotif, dask_df)
        # Compute future
        # searchMotif(self._client, dask_df) # Should return its outputs or save them.
        # return futureML

    def _restart(self):
        print('restart')
        
    def __del__(self):
        print('Destructor call.')

    # Features

    def requestTaskGraph(self, inputData) -> dict:
        # 
        dsk = {
            'computeNativeMovingWindow': (self.computeNativeMovingWindow, inputData)
        }
        return dsk

    # Machine Learning

    def getFutureTasks(self) -> []:
        futures = []
        data = [2, 4, 6, 8]
        futures.append(self._client.submit(computeNativeMovingWindow, data))
        futures.append(self._client.submit(computeStumpyK, data))
        futures.append(self._client.submit(computeFPCA, data))
                
        return futures

    # Features

    def _teensy_detect_activity_self(self, current_frame):
        result = self._selfModel.scan_stream_activity_walk(current_frame)
        maxWalkScore = result['Activity-Walk'].max()
        print('Walk Score:' + str(maxWalkScore))

    def _teensy_detect_anomaly_self(self, current_frame):
        result = self._selfModel.scan_stream_hit(current_frame)
        maxHitScore = result['Anomaly-Hit'].max()
        print('Max Hit Score: ' + str(maxHitScore))

    def _myo_detect_activity(self, current_frame):
        pass

# End of ML class
