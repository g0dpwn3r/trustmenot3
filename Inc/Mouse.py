import logging
import mouse
import time
from inspect import currentframe, getframeinfo

import Log
import Core

class Mouse(Log.Log):

    m = None
    x = 0
    y = 0

    def __init__(self):
        super().__init__(Core.Core.db, Core.Core.verbose)

    def mouseAction(self, t1):
        mouse.move(self.x, self.y, t1)
        super().log("Mouse:", logging.DEBUG, super().get_filepath(),  getframeinfo(currentframe()).lineno,
                     "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.click('left')
        time.sleep(t1)
