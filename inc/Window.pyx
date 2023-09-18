# window.pyx
# cython: language_level=3

import pyautogui
from inspect import currentframe, getframeinfo
import Log
import Core
import logging

cdef class Window(Log.Log):
    cdef list window_region
    cdef list window_portrait
    cdef object window

    def __init__(self, list window_region, list window_portrait):
        super().__init__(Core.Core.db, Core.Core.verbose, Core.Core.flush)
        self.window_region = window_region
        self.window_portrait = window_portrait
        windows = pyautogui.getAllWindows()
        for window in windows:
            if "BlueStacks" in window.title:
                self.window = window
        return

    def checkLandscape(self) -> bool:
        if self.window.left == self.window_region[0] and self.window.top == self.window_region[1]:
            self.log.save("WindowInfo", logging.DEBUG, self.record.pathname, getframeinfo(currentframe()).lineno, "Window is: %s window_region is: %s", (self.window['left'], self.window_region[0]))
            return True
        else:
            return False

    def checkPortrait(self) -> bool:
        if self.window['left'] == self.window_portrait[0] and self.window['top'] == self.window_portrait[1]:
            return True
        else:
            return False

if __name__ == '__main__':
    w = Window([917, 472, 2363, 1308], [1392, 480, 1886, 1308])
    w.checkLandscape()