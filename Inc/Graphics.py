from PIL import Image
import numpy as np
import pytesseract
import math
import logging
import mss

from Inc import Bot

class Graphics:
    im = None
    tesseract = None
    window_region = ()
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

    def testSchreenshot(self, name, region):
        with mss.mss() as sct:
            test = sct.grab(tuple(region))
            mss.tools.to_png(test.rgb, test.size, output=name)

    def checkImage(self):
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.window_region))
            self.testSchreenshot('test2.png', self.window_region)

    def compareImage(self):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        self.testSchreenshot('test.png', self.window_region)
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        logging.info("De tresholdwaarde 1 is {} (compareImage)".format(err))
        return err

    def checkPin(self):
        pin = np.array(Image.open("img/pin.png").convert("RGBA"))
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        err = np.sum((pin.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(pin.shape[0] * pin.shape[1])
        logging.info("De threshold 1 is {} (checkPin)".format(err))
        return err

    def checkCrashed(self):
        crashed = np.array(Image.open("img/crashed.png").convert("RGBA"))
        crashed2 = np.array(Image.open('img/crashed2.png').convert("RGBA"))

        with mss.mss() as sct:
           imcomp = np.array(sct.grab(self.window_region))

        err1 = np.sum((crashed.astype("float") - imcomp.astype("float")) ** 2)
        err1 /= float(crashed.shape[0] * crashed.shape[1])
        err2 = np.sum((crashed2.astype("float") - imcomp.astype("float")) ** 2)
        err2 /= float(crashed2.shape[0] * crashed2.shape[1])
        logging.info("The thresholds are {} {} (checkCrashed)".format(err1, err2))
        if err1 > Bot.Bot.it and err2 > Bot.Bot.it:
            return False

        if err1 > Bot.Bot.it or err2 < Bot.Bot.it:
            return True
        else:
            return False

    def checkBlack(self):
        with mss.mss() as sct:
            im = sct.grab(self.window_region)
            im = Image.frombytes("RGB", im.size, im.bgra, "raw", "BGRX")
        if np.mean(im) < Bot.Bot.it:
          return True
        return False

    def checkError(self):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.error_region))
            self.testSchreenshot('check_error.png', self.error_region)
        data = pytesseract.image_to_string(imcomp, config="--psm 6")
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