import abc

class ManagerProtocol(abc.ABC):
   
    @classmethod
    def __init__(self):
        pass

    @classmethod
    @abc.abstractmethod
    def _start(self) -> None:
        pass
    
    @classmethod
    @abc.abstractmethod
    def _run(self) -> None:
        pass

    @classmethod
    @abc.abstractmethod
    def _restart(self) -> None:
        pass
    
    classmethod
    def _stop(self) -> None:
        pass
    
    @classmethod
    def __del__(self):
        pass