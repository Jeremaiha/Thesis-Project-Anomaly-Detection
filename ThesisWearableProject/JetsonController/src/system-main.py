import threading
import time

import signal
import sys

# from . import ManagerProtocol
from Context.ContextHandler import *
from Context.ManagerProtocol import *

import pandas as pd
import sys, os

# import ManagerProtocol.ManagerProtocol as ManagerProtocol
# from Context.ContextHandler import ContextHandler

#  
class Main(ManagerProtocol):

    def __init__(self):
        self.contextHandler = ContextHandler()
        self.increment = 0.001
        self._restart()

    def _start(self) -> None:
        self.next_t = time.time()
        self.i=0
        self.done = False
        self.contextHandler._start()

    def _run(self) -> None:
        print("hello ", self.i)
        self.next_t += self.increment
        self.i += 1
        self.contextHandler._run()

        if not self.done:
            threading.Timer( self.next_t - time.time(), self._run).start()
    
    def _restart(self) -> None:
        self._start()
        self._run()

    def _stop(self):
        self.contextHandler._stop()
        self.done = True

# End of Main.

# _main = Main()

def main():
    global _main
    main = Main()
    try:
        # _main = Main()
        time.sleep(60*60*2)       # Request timeout/restart, after X time.
    except:
        print('General error occured!')
        _main._stop()
    finally:
        _main.restart()

if __name__ == '__main__':
    main()
