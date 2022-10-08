import pyautogui
import numpy as np
import pytesseract
import math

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
        self.error_region = error_region
        self.check_coins = check_coins
        self.check_wallet_name = check_wallet_name
        self.im = np.array(pyautogui.screenshot('test.jpg', region=self.window_region))
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    def compareImage(self):
        imcomp = np.array(pyautogui.screenshot('compare.jpg', region=self.window_region))
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        # return the MSE, the lower the error, the more "similar"
        # the two images are
        return err

    def checkCrashed(self):
        im = pyautogui.screenshot(region=self.window_region)
        if not im.getbbox():
            return True
        else:
            return False

    def checkError(self):
        imcomp = np.array(pyautogui.screenshot(region=self.error_region))
        data = pytesseract.image_to_string(imcomp, config="--psm 6")
        return data

    def checkCoins(self):
        self.im = np.array(pyautogui.screenshot(region=self.check_coins))
        data = pytesseract.image_to_string(self.im, config="--psm 6")
        try:
            return math.trunc(float(data.replace('$', '')))
        except:
            return 0

    def checkwalletName(self):
        self.im = np.array(pyautogui.screenshot(region=self.check_wallet_name))
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        data = pytesseract.image_to_string(self.im)
        return str(data)