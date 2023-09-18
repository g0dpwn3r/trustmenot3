# graphics.pyx
# cython: language_level=3

import pytesseract
import json
import argparse
import configparser
import math
import cv2
import mss
import logging
import Core
import numpy as np
import os
from PIL import Image
from inspect import currentframe, getframeinfo

cdef class Graphics:
    cdef object im
    cdef object tesseract
    cdef object log
    cdef tuple fullscreen
    cdef tuple window_region
    cdef tuple error_region
    cdef tuple check_coins
    cdef tuple check_wallet_name
    cdef str cash

    def __init__(self, window_region, error_region, check_coins, check_wallet_name):
        self.log = Core.Core.log
        self.window_region = window_region
        self.get_box = window_region
        self.window_region = tuple(window_region)
        self.error_region = tuple(error_region)
        self.check_coins = tuple(check_coins)
        self.check_wallet_name = tuple(check_wallet_name)
        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Init graphics, (window_region) (X1: %d, Y1: %d, X2: %d, Y2: %d); (error_region) (X1: %d, Y1: %d, X2: %d, Y2: %d);"
                     "(check_coins) (X1: %d, Y1: %d, X2: %d, Y2: %d); (check_wallet_name) (X1: %d, Y1: %d, X2: %d, Y2: %d)",
                     (self.window_region[0], self.window_region[1], self.window_region[2], self.window_region[3],
                      self.error_region[0], self.error_region[1], self.error_region[2], self.error_region[3],
                      self.check_coins[0], self.check_coins[1], self.check_coins[2], self.check_coins[3],
                      self.check_wallet_name[0], self.check_wallet_name[1], self.check_wallet_name[2],
                      self.check_wallet_name[3]), None)
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        self.getFullscreen()

    def getFullscreen(self):
        with mss.mss() as sct:
            monitor = sct.monitors[1]

        left = int(monitor['left'])
        top = int(monitor['top'])
        width = int(monitor['width'])
        height = int(monitor['height'])

        self.fullscreen = (left, top, width, height)

    def testSchreenshot(self, name, region):
        with mss.mss() as sct:
            self.log.save("Graphics:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Taking test screenshot for you", None, None)
            test = sct.grab(tuple(region))
            mss.tools.to_png(test.rgb, test.size, output=name)

    def checkImage(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.window_region))
            self.log.save("Graphics:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Checking Image !", None, None)
            self.testSchreenshot('check_image.png', self.window_region)

    def compareImage(self, it):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('compare_image.png', self.window_region)
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        data = detectText(imcomp, '--psm 11')
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "De thresholdwaarde voor compare is (compareImage) (err) %d, (threshold) %d, (condition 1) %r (condition 2) %r",
                      (int(err), int(it), "Import Multi-Coin Wallet" not in data,
                       "Discover" in data or "importing wallet" in data), None)
        while "Import Multi-Coin Wallet" not in data:
            while "Discover" in data or "importing wallet" in data:
                while err > (it - 10000):
                    return True
                else:
                    return False
            else:
                return False
        else:
            return False

    def checkPin(self, it):
        pin = np.array(Image.open("img/pin.png").convert("RGBA"))
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        err = np.sum((pin.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(pin.shape[0] * pin.shape[1])
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "De threshold waarde (checkPin:) is (err) %d, (it) %d, (condition) %r",
                      (err, it, (err < it)), None)
        if err < it:
            return True
        else:
            return False

    def checkPortrait(self, hwnd, extra):
        rect = win32gui.GetWindowRect(hwnd)

    def checkCrashed(self, it):
        crashed = np.array(Image.open("img/crashed.png").convert("RGBA"))

        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))

        err1 = np.sum((crashed.astype("float") - imcomp.astype("float")) ** 2)
        err1 /= float(crashed.shape[0] * crashed.shape[1])
        data = detectText(imcomp, '--psm 11')
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "The thresholds for CheckCrashed; (err1) %d, (it) %d, (condition 1) %r, (condition 2) %r",
                      (err1, it, (err1 < it), ("Import Multi-Coin Wallet" not in data)), None)
        while "Import Multi-Coin Wallet" not in data:
            while err1 > it:
                return True
            else:
                return False
        else:
            return False

    def checkState(self):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('teststate.png', self.window_region)
        data = detectText(imcomp, '--psm 5')
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframe