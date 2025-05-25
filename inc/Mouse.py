import logging
import mouse
import time
import os

from inspect import currentframe, getframeinfo

from inc.Log import Log
from inc.Database import Database
class Mouse:

    m = None
    log = None
    x = 0
    y = 0

    def __init__(self, db, verbose):
        self.log = Log(db, verbose, 100)

    def mouseAction(self, t1):
        mouse.move(self.x, self.y, t1)
        self.log.save("Mouse:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.click('left')

    def mouseDown(self, t1, t2):
        mouse.move(self.x, self.y, t1)
        self.log.save("Mouse:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.press(button='left')
        time.sleep(t2)
        mouse.release(button='left')