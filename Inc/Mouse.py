import logging
import mouse
import time
from inspect import currentframe, getframeinfo

import Log
import os
import Core

class Mouse(Log.Log):

    m = None
    log = None
    x = 0
    y = 0

    def __init__(self):
        self.log = Log.Log()

    def mouseAction(self, t1):
        mouse.move(self.x, self.y, t1)
        self.log.save("Mouse:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.click('left')
        time.sleep(t1)
