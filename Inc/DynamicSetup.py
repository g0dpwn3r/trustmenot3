import configparser

import sys
import pyautogui
import argparse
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

    def __init__(self, config):
        print("Select app")
        self.start_setup()
        self.appList = self.cordinateList[0]
        print("Select all the numbers on the pincode aapp")
        self.start_setup()
        self.pincodeList = self.cordinateList
        print("navigate to passphrase window")
        self.start_setup()
        self.startList = self.cordinateList
        self.resetList.insert(0, self.pincodeList[0])
        self.resetList.append(self.startList)
        print("Select the passphrase field, paste button, and confirm button")
        self.start_setup()
        self.mainList = self.cordinateList
        print("Stel het cashnummer in")
        self.start_setup()
        self.cashList = self.cordinateList
        print("Stel het nummer voor de plakknop in")
        self.start_setup()
        self.pasteList = self.cordinateList
        print("Stel het nummer voor de bevestegingsknop in")
        self.start_setup()
        self.okList = self.cordinateList
        self.config = configparser.ConfigParser()
        self.configDict = {'mainList': self.mainList, 'resetList': self.resetList, 'startList': self.startList,
                           'appList': self.appList, 'pincodeList': self.pincodeList, 'cashList': self.cashList, 'okList': self.okList, 'pasteList': self.pasteList}
        self.config['cord'] = self.configDict
        print("Selecteer de linker boven hoek en de rechter onderhoek van het volgende")
        print("Selecteer de hoeken van het venster")
        self.start_setup()
        self.window_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        print(type(self.window_region ))
        pyautogui.screenshot(self.absolutePath+"check_window.jpg", region=self.window_region)
        print("Selecteer de hoeken van de error boodschap")
        self.start_setup()
        self.error_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_error.jpg", region=self.error_region)
        print("Selecteer de hoeken waar de prijs staat")
        self.start_setup()
        self.check_coins = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_coins.jpg", region=tuple(self.check_coins))
        print("Selecteer de hoeken van de wallet naam")
        self.start_setup()
        self.check_wallet_name = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0], self.cordinateList[1][1]]
        pyautogui.screenshot(self.absolutePath+"check_wallet.jpg", region=tuple(self.check_wallet_name))
        self.config['region'] = {'window_region': self.window_region, 'error_region': self.error_region, 'check_coins': self.check_coins, 'check_wallet_name': self.check_wallet_name}
        with open(self.absolutePath+config, 'w') as configfile:
            self.config.write(configfile)
        configfile.close()
        print("Setup is nu klaar")

    def setup(self):
        with mouse.Listener(on_click=self.on_click) as m:
             m.join()

    def start_setup(self):
        with keyboard.Listener(on_press=self.on_press) as k:
            self.setup()
            k.join()

    def on_press(self, key):
        if key == Key.space:
            self.running = True
            self.cordinateList = []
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
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-cf', '--configfile', required=True, type=str,
                        help="Het pad naar de cordinaten bestand gemaakt met setup_wizard.py")
    args = parser.parse_args()
    DynamicSetup(args.configfile)