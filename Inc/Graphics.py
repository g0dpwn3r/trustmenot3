from PIL import Image
import argparse
import json
import configparser
import numpy as np
import pytesseract
import math
import cv2
import mss
import time
import logging

class Graphics:
    im = None
    tesseract = None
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
            test = sct.grab(tuple(region))
            mss.tools.to_png(test.rgb, test.size, output=name)

    def checkImage(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.window_region))
            #self.testSchreenshot('check_image.png', self.window_region)

    def compareImage(self, it):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('compare_image.png', self.window_region)
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        print("De tresholdwaarde voor compare is {} (compareImage) And threshold is {} And conditions is {}".format(err, it, err > it))
        data = self.detectText(imcomp)
        print("Import Multi-Coin Wallet" not in data)
        print("Settings" in data)
        print("Importing wallet" in data)
        if "Import Multi-Coin Wallet" not in data:
            if "Discover" in data or "Importing wallet" in data:
                if err > (it - 1500):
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
        print(("De threshold voor waarde is {} (checkPin) (is) {} (condition) {}".format(err, it, (err < it))))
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
        print("The thresholds are {} {} (checkCrashed) en de waarde is {} en {} De conditie is {}".format(err1, err2, it, it2, (err1 > it or err2 > it)))
        print(data)
        print("Import Multi-Coin Wallet" not in data)
        if err1 > it or err2 > it2:
            if "Import Multi-Coin Wallet" not in data:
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
        if "Import Multi-Coin Wallet" in data or "Importing wallet" in data:
            return False
        else:
            return True

    def detectText(self, img):
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        img = 255 - cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        img = cv2.GaussianBlur(img, (3, 3), 0)
        data = pytesseract.image_to_string(img, config='--psm 11')
        return data

    def checkBlack(self):
        with mss.mss() as sct:
            im = sct.grab(self.window_region)
            im = Image.frombytes("RGB", im.size, im.bgra, "raw", "BGRX")
        #print("This is the black value %s"%(np.mean(im)))
        if np.mean(im) < 100:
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
            return math.trunc(float(data.replace('$', '')))
        except:
            return 0

    def checkwalletName(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.check_wallet_name))
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        data = pytesseract.image_to_string(self.im)
        return str(data)

    def checkBluestacks(self, it):
        crashed = np.array(Image.open("img/bluestacks_error.png").convert("RGBA"))
        with mss.mss() as sct:
            bluestacks = np.array(sct.grab(self.window_region))
            self.testSchreenshot('bluestacks.png', self.window_region)
        err = np.sum((crashed.astype("float") - bluestacks.astype("float")) ** 2)
        err /= float(crashed.shape[0] * crashed.shape[1])
        print('The value of error: %s,\nThe value of ImageThreshold: %s,\nThe if statement is %r'%(err, it, err < it ))
        print('statement 1 is: %r,\nstatement 2 is: %r'%(err < it, "BlueStacks" not in self.detectText(bluestacks)))
        print('statement main is: %r' % (err < it and "BlueStacks" not in self.detectText(bluestacks)))
        if err < it and "BlueStacks" not in self.detectText(bluestacks):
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
