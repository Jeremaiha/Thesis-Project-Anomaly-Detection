import abc
from enum import IntEnum

class ModelState(IntEnum):
    Start = 0
    Complutable = 1
    Computing = 2
    Blocked = 3
    Done = 4


class ML_ModelProtocol(abc.ABC):
    
    @classmethod
    def __init__(self):
        pass

    @classmethod
    @abc.abstractmethod
    def _feed_with_data(self, data) -> None:
        pass
    
    @classmethod
    @abc.abstractmethod
    def _assemble(self) -> None:
        pass

    @classmethod
    @abc.abstractmethod
    def _predict(self) -> dict:
        pass

    @classmethod
    def __del__(self):
        pass

    @abc.abstractproperty
    def state(self) -> ModelState:
        return ModelState.Start
    