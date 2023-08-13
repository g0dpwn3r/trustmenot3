import logging
import mouse
from inspect import currentframe, getframeinfo

import os
import Core

class Mouse():

    m = None
    log = None
    x = 0
    y = 0

    def __init__(self):
        self.log = Core.Core.log

    def mouseAction(self, t1):
        mouse.move(self.x, self.y, t1)
        self.log.save("Mouse:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.click('left')
