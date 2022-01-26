import threading
import time

import signal
import sys

def sigint_handler(signal, frame):
    print('Interrupted by me')
    main.stop()
    # shutdon client
    # sys.exit(0)

class Main():
    def __init__(self, increment):
        self.next_t = time.time()
        self.i=0
        self.done=False
        self.increment = increment
        self._run()

    def _run(self):
        print("hello ", self.i)
        self.next_t+=self.increment
        self.i+=1
        if not self.done:
            threading.Timer( self.next_t - time.time(), self._run).start()
    
    def stop(self):
        self.done=True

# End of Main.

# Run Code..
# signal.signal(signal.SIGINT, signal.SIG_IGN)
signal.signal(signal.SIGINT, sigint_handler)

main = Main(increment = 1)
time.sleep()
main.stop()
