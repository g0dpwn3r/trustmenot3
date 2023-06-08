import pytesseract
import json
import argparse
import configparser
import math
import cv2
import mss
import logging

from inspect import currentframe, getframeinfo

import numpy as np
import os

from PIL import Image

import Log
import Core

class Graphics():
    im = None
    tesseract = None
    log = None
    fullscreen = ()
    window_region = ()
    window_portrait = ()
    error_region = ()
    check_coins = ()
    check_wallet_name = ()
    cash = ""

    def __init__(self, window_region, error_region, check_coins, check_wallet_name):
        self.window_region = window_region
        self.get_box = window_region
        self.window_region = tuple(window_region)
        self.error_region = tuple(error_region)
        self.check_coins = tuple(check_coins)
        self.check_wallet_name = tuple(check_wallet_name)
        self.log = Log.Log()
        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Init graphics, (window_region) (X1: %d, Y1: %d, X2: %d, Y2: %d); (error_region) (X1: %d, Y1: %d, X2: %d, Y2: %d);"
                     "(check_coins) (X1: %d, Y1: %d, X2: %d, Y2: %d); (check_wallet_name) (X1: %d, Y1: %d, X2: %d, Y2: %d)", (self.window_region[0], self.window_region[1], self.window_region[2], self.window_region[3],
                                                                                                                              self.error_region[0], self.error_region[1], self.error_region[2], self.error_region[3],
                                                                                                                              self.check_coins[0], self.check_coins[1], self.check_coins[2], self.check_coins[3],
                                                                                                                              self.check_wallet_name[0], self.check_wallet_name[1],
                                                                                                                              self.check_wallet_name[2], self.check_wallet_name[3]), None)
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
                         "Taking test schreenshot for you", None
                         , None)
            test = sct.grab(tuple(region))
            mss.tools.to_png(test.rgb, test.size, output=name)

    def checkImage(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.window_region))
            self.log.save("Graphics:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Checking Image !", None
                         , None)
            #self.testSchreenshot('check_image.png', self.window_region)

    def compareImage(self, it):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('compare_image.png', self.window_region)
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        data = self.detectText(imcomp)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "De tresholdwaarde voor compare is (compareImage) (err) %d, (threshold) %d, (condition 1) %r (condition 2) %r",
                     (int(err), int(it), "Import Multi-Coin Wallet" not in data, "Discover" in data or "importing wallet" in data), None)
        while "Import Multi-Coin Wallet" not in data:
            while "Discover" in data or "importing wallet" in data:
                while err > (it - 1500):
                    return True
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
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "De threshold voor waarde (checkPin:) is (err) %d, (it) %d, (condition) %r", (err, it, (err < it)), None)
        if err < it:
            return True
        else:
            return False

    def checkPortrait(self, hwnd, extra):
       rect = win32gui.GetWindowRect(hwnd)


    def checkCrashed(self, it, it2):
        crashed = np.array(Image.open("img/crashed.png").convert("RGBA"))
        crashed2 = np.array(Image.open('img/crashed2.png').convert("RGBA"))

        with mss.mss() as sct:
           imcomp = np.array(sct.grab(self.window_region))

        err1 = np.sum((crashed.astype("float") - imcomp.astype("float")) ** 2)
        err1 /= float(crashed.shape[0] * crashed.shape[1])
        err2 = np.sum((crashed2.astype("float") - imcomp.astype("float")) ** 2)
        err2 /= float(crashed2.shape[0] * crashed2.shape[1])
        data = self.detectText(imcomp)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "The thresholds for CheckCrashed; (err1) %d, (err2) %d, (it) %d, (it2) %d, (condition 1) %r, (condition 2) %r", (err1, err2, it, it2, (err1 > it and err2 > it), ("Import Multi-Coin Wallet" not in data)), None)
        while "Import Multi-Coin Wallet" not in data:
            while err1 > it and err2 > it2:
                return False
            else:
                return True
        else:
            return True


    def checkState(self):
        with mss.mss() as sct:
           imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('teststate.png', self.window_region)
        data = self.detectText(imcomp)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "CheckState (condition) %r", ["Import Multi-Coin Wallet" in data], None)
        while "Import Multi-Coin Wallet" in data or "Importing wallet" in data:
            return False
        else:
            return True

    def detectText(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img = 255 - cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        img = cv2.GaussianBlur(img, (3, 3), 0)
        data = pytesseract.image_to_string(img, config='--psm 6')
        return data

    def checkBlack(self):
        with mss.mss() as sct:
            im = sct.grab(self.window_region)
            im = Image.frombytes("RGB", im.size, im.bgra, "raw", "BGRX")
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "This is the black value %s", str(np.mean(im)), None)
        while np.mean(im) < 100:
            return True
        else:
            return False

    def checkError(self):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.error_region))
            self.testSchreenshot('check_error.png', self.error_region)
        data = self.detectText(imcomp)
        return data

    def checkCoins(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.check_coins))
        data = pytesseract.image_to_string(self.im, config="--psm 6")
        try:
            ret = math.trunc(float(data.replace('$', '')))
            self.log.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Coin value is %.2f", (ret, None))
            return ret
        except:
            return 0

    def checkwalletName(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.check_wallet_name))
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        data = pytesseract.image_to_string(self.im)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "checkWalletName: (data) %s", str(data), None)
        return str(data)

    def checkBluestacks(self, it):
        crashed = np.array(Image.open("img/bluestacks_error.png").convert("RGBA"))
        with mss.mss() as sct:
            bluestacks = np.array(sct.grab(self.window_region))
            self.testSchreenshot('bluestacks.png', self.window_region)
        err = np.sum((crashed.astype("float") - bluestacks.astype("float")) ** 2)
        err /= float(crashed.shape[0] * crashed.shape[1])
        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                    "checkBluestacks; (err) %.2f, (it) %d, (condition) %r",
                     (err, it, (err < it and "BlueStacks" not in self.detectText(bluestacks))), None, None)
        while err < it and "BlueStacks" not in self.detectText(bluestacks):
            return True
        else:
            return False

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-cf', '--configfile', required=True, type=str,
                        help="Het pad naar de cordinaten bestand gemaakt met setup_wizard.py")
    parser.add_argument('-sn', '--screenshotname', required=True, type=str, help="Een naam voor een testscreenshot")
    args = parser.parse_args()

    file = args.configfile
    config = configparser.ConfigParser()

    window_region = ""
    error_region = ""
    check_coins = ""
    check_wallet_name = ""

    if config.read(file):
        config.read(file)
        for section in config.sections():
            if section == 'region':
                for k, v in config.items(section):
                    v = json.loads(v)
                    if k == 'window_region':
                        window_region = v
                    elif k == 'error_region':
                        error_region = v
                    elif k == 'check_coins':
                        check_coins = v
                    elif k == 'check_wallet_name':
                        check_wallet_name = v
                    else:
                        print("Corupted config file !")

    g = Graphics(window_region, error_region, check_coins, check_wallet_name)
    with mss.mss() as sct:
        monitor = sct.monitors[1]

    left = monitor['left']
    top = monitor['top']
    width = monitor['width']
    height = monitor['height']

    g.testSchreenshot(args.screenshotname, window_region)
