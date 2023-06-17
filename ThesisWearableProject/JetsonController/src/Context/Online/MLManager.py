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
            if dataDict is not None:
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
        state_keys = SystemState.__members__.keys()
        print(self._current_classification)
        for classification_key in self._current_classification:
            probability_result = self._current_classification[classification_key]
            if probability_result is not None and probability_result > state_score[1]:
                state_score[0] = classification_key
                state_score[1] = probability_result
                
        return state_score[0]
