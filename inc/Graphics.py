import pytesseract
import json
import argparse
import configparser
import math
import platform
import cv2
import time
import mss
import win32gui
import sys
import logging
import os

import pygetwindow as gw

from inc.Database import Database
from inspect import currentframe, getframeinfo
from Xlib import display
from PIL import Image
from pathlib import Path
import numpy as np


from inc.Log import Log

def detectText(img):
    img = Image.fromarray(img)
    if img.mode == "F":
        img = img.convert('RGB')
    data = pytesseract.image_to_string(img, config="--psm 11")
    return data

class Graphics():

    im = None
    tesseract = None
    log = None

    x = 0
    y = 0
    width = 0
    length = 0

    sctRegion = ()
    fullscreen = ()
    window_region = ()
    window_portrait = ()
    error_region = ()
    check_coins = ()
    check_wallet_name = ()
    prefix = ""
    cash = ""
    window_title = "Bluestacks App Player 2"

    def __init__(self, window_region, error_region, check_coins, check_wallet_name, window_portrait, window_title, verbose):
        self.prefixpath()
        self.log = Log(Database, verbose, 25)
        self.window_region = window_region
        self.get_box = window_region
        self.window_region = tuple(window_region)
        self.error_region = tuple(error_region)
        self.check_coins = tuple(check_coins)
        self.check_wallet_name = tuple(check_wallet_name)
        self.window_title = window_title
        self.window_portrait = tuple(window_portrait)
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        self.getFullscreen()

    def get_resource_path(self, relative_path):
        """
        Get the absolute path to a resource, handling both development and PyInstaller bundled environments.
        """
        try:
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath("img")

        return os.path.join(base_path, relative_path)

    def detectDisplayFckery(self):
        hwnd = win32gui.FindWindow(None, self.window_title)
        rect = win32gui.GetWindowRect(hwnd)
        displacement = 0
        if self.checkLandscape():
            displacement = self.checkWindow(rect, self.window_region)
        else:
            displacement = self.checkWindow(rect, self.window_portrait)

    def checkWindow(self, rect, windowtype):
        if rect != windowtype:
            ex_window_x = windowtype[0]
            ex_window_y = windowtype[1]
            ex_window_length = windowtype[2] - windowtype[0]
            ex_window_width = windowtype[4] - windowtype[1]

            self.x = rect[0]
            self.y = rect[1]
            self.width = rect[2] - rect[0]
            self.length = rect[4] - rect[1]

            if ex_window_x < self.x or ex_window_y < self.y:
                return self.calculateWindowDisplacement(ex_window_width, ex_window_length)
            elif ex_window_x > self.x or ex_window_y > self.y:
                return self.calculateWindowDisplacement(ex_window_width, ex_window_length)
            else:
                return False
        return None

    def calculateWindowDisplacement(self, ex_window_width, ex_window_length):
        #venster wordt groter
        if ex_window_width < self.width or ex_window_length < self.length:
            return [(self.width - ex_window_width), (self.length - ex_window_length)]
        #venster wordt kleiner
        elif ex_window_width > self.width or ex_window_length > self.length:
            return [(self.width - ex_window_width), (self.length - ex_window_length)]
        else:
            return [0, 0]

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
            self.setRegionPlaceholder(region)
            test = sct.grab(self.sctRegion)
            img = Image.frombytes('RGB', (test.width, test.height), test.rgb)
            save_path = Path(self.get_resource_path("img"))
            save_path.mkdir(parents=True, exist_ok=True)
            img.save(save_path / name, "TIFF")

    def checkImage(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.window_region)
            self.im = np.array(sct.grab(self.sctRegion))
            self.im = np.dot(self.im[...,:3], [0.2989, 0.5870, 0.1140])
            _, self.im = cv2.threshold(self.im, 150, 255, cv2.THRESH_BINARY)
            self.log.save("Graphics:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Checking Image !", None
                         , None)
            self.testSchreenshot('check_image.tiff', self.window_region)

    def compareImage(self, it):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.window_region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
            imcomp = cv2.resize(imcomp, (self.im.shape[1], self.im.shape[0]), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
            _, imcomp = cv2.threshold(imcomp, 150, 255, cv2.THRESH_BINARY)
        self.testSchreenshot('compare_image.tiff', self.window_region)
        err = np.sum((self.im.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(self.im.shape[0] * self.im.shape[1])
        data = detectText(imcomp)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "De tresholdwaarde voor compare is (compareImage) (err) %d, (threshold) %d, (condition 1) %r, (condition 2) %r",
                     (int(err), int(it), "Import Multi-Coin Wallet" not in data, err > it), None)
        if err <= 0:
            return False
        if "Import Multi-Coin Wallet" not in data:
            if err > it:
                return True
            else:
                return False
        else:
            return False

    def setRegionPlaceholder(self, window):
        self.sctRegion = (window[0], window[1], window[2], window[3])


    def checkPin(self, it):
        time.sleep(2)
        pin = np.array(Image.open(Path(self.get_resource_path("img") + "/pin.tiff").resolve()).convert("RGBA"))
        pin = np.dot(pin[...,:3], [0.2989, 0.5870, 0.1140])
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.window_region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
            imcomp = cv2.resize(imcomp, (pin.shape[1], pin.shape[0]), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
            _, imcomp = cv2.threshold(imcomp, 150, 255, cv2.THRESH_BINARY)

        err = np.sum((pin.astype("float") - imcomp.astype("float")) ** 2)
        err /= float(pin.shape[0] * pin.shape[1])
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "De threshold voor waarde (checkPin:) is (err) %d, (it) %d, (condition) %r", (err, it, (err < it)), None)
        if err > it:
            return True
        else:
            return False

    def checkLandscape(self):
        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                      getframeinfo(currentframe()).lineno, "The operating system is %s", (platform.system()), None)
        if platform.system() == "Windows":
            hwnd = win32gui.FindWindow(None, self.window_title)
            if hwnd:
                rect = win32gui.GetWindowRect(hwnd)
                self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                              getframeinfo(currentframe()).lineno, "The window cordinates are: %s\n, the window region landscape is: %s \n, the window region portrait: %s\n,the landscape condition is: %r\n, the portrait condition is %r", (str(rect), str(self.window_region), str(self.window_portrait), (self.window_region == rect), (self.window_portrait == rect)), None)
                if self.window_region == rect:
                    self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                                  getframeinfo(currentframe()).lineno, "The window is in landscape mode", None, None)
                    return True
                elif self.window_portrait == rect:
                    self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                                  getframeinfo(currentframe()).lineno, "The window is in portrait mode", None, None)
                    return False
                else:
                      return False
            else:
                self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "The window %s is not found !", self.window_title, None)
                return False
        else:
            d = display.Display()
            root = d.screen().root
            window_ids = root.get_full_property(display.Xatom._NET_CLIENT_LIST, 0).value

            for window_id in window_ids:
                window = d.create_resource_object('window', window_id)
                window_name_prop = window.get_full_property(display.Xatom.WM_NAME, 0)
                if window_name_prop and self.window_title in window_name_prop.value:
                    geometry = window.get_geometry()
                    top_left_x = geometry.x
                    top_left_y = geometry.y
                    bottom_right_x = top_left_x + geometry.width
                    bottom_right_y = top_left_y + geometry.height
                    rect = [[top_left_x, top_left_y], [bottom_right_x, bottom_right_y]]
                    self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                                  getframeinfo(currentframe()).lineno,
                                  "The window cordinates are: %s\n, the window region landscape is: %s \n, the window region portrait: %s\n,the landscape condition is: %r\n, the portrait condition is %r",
                                  (str(rect), str(self.window_region), str(self.window_portrait),
                                   (self.window_region == rect), (self.window_portrait == rect)))
                    if self.window_region == rect:
                        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno, "The window is in landscape mode")
                        return True
                    elif self.window_portrait == rect:
                        self.log.save("Graphics:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno, "The window is in portrait mode")
                        return False
                    else:
                        return False
                else:
                    return False
            return False

    def checkAboard(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.error_region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
            _, imcomp = cv2.threshold(imcomp, 150, 255, cv2.THRESH_BINARY)
            self.testSchreenshot('check_aboard.tiff', self.error_region)
        data = detectText(imcomp)
        return data

    def prefixpath(self):
        self.prefix = Path(os.path.dirname(os.path.abspath(__file__)))
        self.prefix = Path(self.prefix).resolve().parent

    def checkCrashed(self, it, region):
        chrashed = np.array(Image.open(Path(self.get_resource_path("img") + "/chrashed.tiff").resolve()).convert("RGBA"))
        chrashed = np.dot(chrashed[...,:3], [0.2989, 0.5870, 0.1140])
        chrashed_port = np.array(Image.open(Path(self.get_resource_path("img") + "/chrashed_port.tiff").resolve()).convert("RGBA"))
        chrashed_port = np.dot(chrashed_port[...,:3], [0.2989, 0.5870, 0.1140])
        self.testSchreenshot('checkproblem.tiff', self.window_region)
        with mss.mss() as sct:
            self.setRegionPlaceholder(region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imtext = sct.grab(self.sctRegion)
            data = detectText(imcomp)
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
        if self.checkLandscape():
            imcomp = cv2.resize(imcomp, (chrashed.shape[1], chrashed.shape[0]), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
            _, imcomp = cv2.threshold(imcomp, 150, 255, cv2.THRESH_BINARY)
            err1 = np.sum((chrashed.astype("float") - imcomp.astype("float")) ** 2)
            err1 /= float(chrashed.shape[0] * chrashed.shape[1])
        else:
            _, imcomp = cv2.threshold(imcomp, 150, 255, cv2.THRESH_BINARY)
            err1 = np.sum((chrashed_port.astype("float") - imcomp.astype("float")) ** 2)
            err1 /= float(chrashed_port.shape[0] * chrashed_port.shape[1])
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "The thresholds for CheckCrashed; (err1) %d, (it) %d, (condition 1) %r, (condition 2) %r", (err1, it, (err1 < it), ("Import Multi-Coin Wallet" not in data)), None)
        if err1 < 0:
            return False
        if "Import Multi-Coin Wallet" not in data:
            if err1 > it:
                return True
            else:
                return False
        else:
            return True


    def checkState(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.window_region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
        self.testSchreenshot('teststate.tiff', self.window_region)
        data = detectText(imcomp)
        imcomp = None
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "CheckState (condition) %r", ["Import Multi-Coin Wallet" in data], None)
        if "Import Multi-Coin Wallet" in data or "Importing wallet" in data:
            return False
        else:
            return True

    def checkBlack(self):
        with mss.mss() as sct:
            if self.checkLandscape():
                self.setRegionPlaceholder(self.window_region)
                im = np.array(sct.grab(self.sctRegion))
                im = cv2.resize(im, (self.window_region[2], self.window_region[3]), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
                im = cv2.resize(im, (self.window_portrait[2], self.window_portrait[3]), fx=0.5, fy=0.5, interpolation=cv2.INTER_LINEAR)
                im = np.dot(im[..., :3], [0.2989, 0.5870, 0.1140])
            else:
                self.setRegionPlaceholder(self.window_portrait)
                im = cv2.cvtColor(sct.grab(self.sctRegion), cv2.COLOR_BGR2GRAY)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno, "This is the black value %s", str(np.mean(im)), None)
        if np.mean(im) < 250:
            return False
        else:
            return True

    def checkError(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.error_region)
            imcomp = np.array(sct.grab(self.sctRegion))
            imcomp = np.dot(imcomp[...,:3], [0.2989, 0.5870, 0.1140])
            self.testSchreenshot('check_error.tiff', self.error_region)
        data = detectText(imcomp)
        return data

    def checkCoins(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.check_coins)
            self.im = np.array(sct.grab(self.sctRegion))
            self.im = np.dot(self.im[...,:3], [0.2989, 0.5870, 0.1140])
        data = detectText(self.im)
        try:
            ret = math.trunc(float(data.replace('$', '')))
            self.log.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Coin value is %.2f", (ret, None))
            return ret
        except:
            return 0

    def checkwalletName(self):
        with mss.mss() as sct:
            self.setRegionPlaceholder(self.check_wallet_name)
            self.im = np.array(sct.grab(self.sctRegion))
            self.im = np.dot(self.im[...,:3], [0.2989, 0.5870, 0.1140])
        pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        data = detectText(self.im)
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "checkWalletName: (data) %s", str(data), None)
        return str(data)

    def checkBluestacks(self, it):
        foreground_window = win32gui.GetWindowText(win32gui.GetForegroundWindow())
        bluestacks_windows = [w for w in gw.getWindowsWithTitle('BlueStacks App Player')]
        self.log.save("Graphics:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "Bluestacks is running: %r", (bluestacks_windows == True and foreground_window == True and "Bluestacks App Player" in foreground_window), None)
        if bluestacks_windows:
            if foreground_window and "BlueStacks App Player" in foreground_window:
                return True
            else:
                return False
        else:
            return False

    def __del__(self):
        self.im = None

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
    windows_portrait = ""
    window_title = "BlueStacks"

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
                    elif k == 'window_portrait':
                        window_portrait = v
                    elif k == 'window_title':
                        window_title = v
                    else:
                        print("Corupted config file !")

    g = Graphics(window_region, error_region, check_coins, check_wallet_name, windows_portrait, window_title)
    print(g.prefix)
    g.prefix = Path(g.prefix).resolve().parent
    g.checkCrashed(165000, window_region)

