import logging

import pyautogui

from inspect import currentframe, getframeinfo

from inc.Core import Core
from inc.Log import Log

class Window(Log):

    log = None
    window_region = []
    window_portrait = []
    window = []

    def __init__(self, window_region, window_portrait):
        super().__init__(Core.db, Core.verbose, Core.flush)
        self.window_region = window_region
        self.window_portrait = window_portrait
        windows = pyautogui.getAllWindows()
        for window in windows:
            if "BlueStacks" in window.title:
                self.window = window
        return

    def checkLandscape(self):
        if self.window.left == self.window_region[0] and self.window.top == self.window_region[1]:
            self.log.save("WindowInnfo", logging.DEBUG, self.record.pathname, getframeinfo(currentframe()).lineno, "Window is: %s window_region is: %s", (self.window['left'], self.window_region[0]))
            return True
        else:
            return False

    def checkPortrait(self):
        if self.window['left'] == self.window_portrait[0] and self.window['top'] == self.window_portrait[1]:
            return True
        else:
            return False

if __name__ == '__main__':
    w = Window([917, 472, 2363, 1308], [1392, 480, 1886, 1308])
    w.checkLandscape()