import configparser

import sys
import pyautogui
from pynput import mouse
from pynput import keyboard
from pynput.keyboard import Key

class DynamicSetup:

    absolutePath = "H:/code/Trustmenot3/"
    cordinateList = []
    mainList = []
    resetList = []
    startList = []
    appList = []
    pincodeList = []
    cashList = []
    okList = []
    pasteList = []
    window_region = ()
    error_region = ()
    check_coins = ()
    check_wallet_name = ()
    running = False
    configDict = {'mainList': [], 'resetList': [], 'startList': [], 'appList': [], 'pincodeList': [], 'cashList': [], 'okList': [], 'pasteList': []}
    max = 1
    i = 1

    def __init__(self):
        print("Select app")
        self.key_confirm()
        self.setup()
        self.appList = self.cordinateList[0]
        print("Select all the numbers on the pincode aapp")
        self.key_confirm()
        self.setup()
        self.pincodeList = self.cordinateList
        print("navigate to passphrase window")
        self.key_confirm()
        self.setup()
        self.startList = self.cordinateList
        self.resetList.insert(0, self.pincodeList[0])
        self.resetList.append(self.startList)
        print("Select the passphrase field, paste button, and confirm button")
        self.key_confirm()
        self.setup()
        self.mainList = self.cordinateList
        self.cashList = self.resetList[0]
        self.pasteList = self.mainList[0]
        self.okList = self.mainList[2]
        self.config = configparser.ConfigParser()
        self.configDict = {'mainList': self.mainList, 'resetList': self.resetList, 'startList': self.startList,
                           'appList': self.appList, 'pincodeList': self.pincodeList, 'cashList': self.cashList, 'okList': self.okList, 'pasteList': self.pasteList}
        self.config['cord'] = self.configDict
        print("Selecteer de linker boven hoek en de rechter onderhoek van het volgende")
        print("Selecteer de hoeken van het venster")
        self.key_confirm()
        self.setup()
        self.window_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        print(type(self.window_region ))
        pyautogui.screenshot(self.absolutePath+"check_window.jpg", region=self.window_region)
        print("Selecteer de hoeken van de error boodschap")
        self.key_confirm()
        self.setup()
        self.error_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_error.jpg", region=self.error_region)
        print("Selecteer de hoeken waar de prijs staat")
        self.key_confirm()
        self.setup()
        self.check_coins = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_coins.jpg", region=tuple(self.check_coins))
        print("Selecteer de hoeken van de wallet naam")
        self.key_confirm()
        self.setup()
        self.check_wallet_name = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_wallet.jpg", region=tuple(self.check_wallet_name))
        self.config['region'] = {'window_region': self.window_region, 'error_region': self.error_region, 'check_coins': self.check_coins, 'check_wallet_name': self.check_wallet_name}
        with open(self.absolutePath+'dynamic_config.ini', 'w') as configfile:
            self.config.write(configfile)
        configfile.close()
        print("Setup is nu klaar")

    def setup(self):
        with mouse.Listener(on_click=self.on_click) as m:
             m.join()

    def key_confirm(self):
        with keyboard.Listener(on_press=self.on_press) as k:

            k.join()

    def on_press(self, key):
        if key == Key.space:
            self.running = True
            self.cordinateList = []
            return False
        elif key == Key.tab:
            self.running = False
            return False
        elif key == Key.esc:
            sys.exit()
        else:
            print("Please press the space button !")

    def on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.left:
            if self.running:
                print([x, y])
                self.cordinateList.append([x, y])
            else:
                return False

if __name__ == '__main__':
    DynamicSetup()