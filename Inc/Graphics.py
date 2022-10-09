import mss
import pyautogui
import numpy as np
import pytesseract
import math
import mss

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
        self.window_region = {'top': self.window_region[0], 'left': self.window_region[1],
                             'width': self.window_region[2], 'height': self.window_region[3]}
        self.error_region = error_region
        self.error_region = {'top': self.error_region[0], 'left': self.error_region[1], 'width': self.error_region[2],
                             'height': self.error_region[3]}
        self.check_coins = check_coins
        self.check_coins = {'top': self.check_coins[0], 'left': self.check_coins[1],
                            'width': self.check_coins[2], 'height': self.check_coins[3]}
        self.check_wallet_name = check_wallet_name
        self.check_wallet_name = {'top': self.check_wallet_name[0], 'left': self.check_wallet_name[1],
                                  'width': self.check_wallet_name[2], 'height': self.check_wallet_name[3]}
        with mss.mss() as sct:
            self.im = np.array(sct.grab(self.window_region))
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

    def compareImage(self):
        print(self.window_region)
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.window_region))
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        # return the MSE, the lower the error, the more "similar"
        # the two images are
        return err

    def checkCrashed(self):
        with mss.mss() as sct:
            im = pyautogui.screenshot(region=self.get_box)
        if not im.getbbox():
            return True
        else:
            return False

    def checkError(self):
        with mss.mss() as sct:
            imcomp = np.array(sct.grab(self.error_region))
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