from ..ManagerProtocol import ManagerProtocol
# from .ML_Models import ML_SelfMind, ML_PatternMatch, ML_MemoryNNetwork
from ..SandboxStates import ModelType, SystemState
from .ML_Models.ML_SelfMind import ML_SelfMind
from .ML_Models.ML_MemoryNNetwork import ML_MemoryNNetwork
from .ML_Models.ML_PatternMatch import ML_PatternMatch

class MLManager(ManagerProtocol):
        
    # Life-Cycle

    def __init__(self):
        self._models = dict.fromkeys(ModelType.values())
        self._current_key_model = None
        self._current_classification = None
        self._key = ModelType.algorithmic

    def _start(self):
        self._current_key_model = self._key
        if self._key == ModelType.algorithmic:
            self._models[str(self._key)] = ML_SelfMind()            
        elif self._key == ModelType.pattern_matching:
            self._models[str(self._key)] = ML_PatternMatch()
        elif self._key == ModelType.memory_neural_network:
            self._models[str(self._key)] = ML_MemoryNNetwork()

        self._runnable_model = self._models[str(self._key)]

    def _run(self, dataDict=None):
        if self._current_key_model is not None:
            if dataDict is None:
                self._runnable_model._feed_with_data(dataDict)
            self._runnable_model._assemble()
            self._current_classification = self._runnable_model._predict()

    def _restart(self):
        self._current_key_model = None
        self._current_classification = None
        
    def __del__(self):
        print('Destructor call.')

    # Features

    def most_relevent_classification(self):
        if self._current_classification is None:
            return None

        state_score = [SystemState.Unrecognized, 0]
        state_keys = SystemState.values()
        for state_key in state_keys:
            if state_key in self._current_classification:
                probability_result = self._current_classification[state_key]
                if probability_result is not None and probability_result > state_score[1]:
                    state_score[0] = SystemState.key_by(state_key)
                    state_score[1] = probability_result

        return state_score[0]



# Snippet for MASS.
# pattern_match = ML_PatternMatch()
# pattern_match._feed_with_data({
#     'pushups_file': './test-v2-10Pushups.csv',
#     'Q_start': 8050,
#     'Q_end': 11250,
#     'T_start': 11000,
#     'T_end': 15000
# })
# predictions = pattern_match._predict()
# print(predictions)


# End of ML class
 # def _detect_frames(self, data_key, data):
    #     data_limit = 0
    #     if data_key == TermToSensors.Myo_EMG.value:
    #         data_limit = self._storage_limit_by_node[TermToSensors.Myo_EMG.value]

    #         if len(self._data_by_key[data_key]) > data_limit:
    #             self._mlManager._myo_detect_activity(self._data_by_key[data_key])
    #             self._data_by_key[data_key] = None
        
    #     elif data_key == TermToSensors.Myo_Motion.value:
    #         data_limit = self._storage_limit_by_node[TermToSensors.Myo_Motion.value]

    #         if len(self._data_by_key[data_key]) > data_limit:
    #             self._mlManager._myo_detect_activity(self._data_by_key[data_key])
    #             self._data_by_key[data_key] = None

    #     elif data_key == TermToSensors.Teensy.value:
    #         data_limit = self._storage_limit_by_node[TermToSensors.Teensy.value]

    #         if len(self._data_by_key[data_key]) > data_limit/2 - 100 and len(self._data_by_key[data_key]) > data_limit/2 + 100:
    #             self._mlManager._teensy_detect_anomaly(self._data_by_key[data_key])

    #         if len(self._data_by_key[data_key]) > data_limit:
    #             self._mlManager._teensy_detect_activity(self._data_by_key[data_key])

    #             self._data_by_key[data_key] = None