import mouse
import time

from Inc import Bot

class Mouse:

    m = None
    x = 0
    y = 0

    def mouseAction(self, t1):
        mouse.move(self.x, self.y, t1)
        mouse.click('left')
        time.sleep(t1)
