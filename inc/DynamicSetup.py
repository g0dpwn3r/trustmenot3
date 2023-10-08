import configparser

import sys
import argparse
import time


import pyautogui
from Core import Core
import Mouse
import pyperclip as pc

from pynput import mouse
from pynput import keyboard
from pynput.keyboard import Key

class SetupWizard():

    absolutePath = "H:/code/Trustmenot3/"
    cordinateList = []
    freshList = []
    mainList = []
    startList = []
    appList = []
    pincodeList = []
    cashList = []
    okList = []
    pasteList = []
    closeList = []
    window_region = ()
    error_region = ()
    check_coins = ()
    check_wallet_name = ()
    running = False
    exiting = False
    defaultWallet = "any season waste lock tape nasty flight immense nest unable pulp issue"
    configDict = {'mainList': [], 'startList': [], 'appList': [], 'pincodeList': [], 'cashList': [], 'okList': [], 'pasteList': [], 'freshList': [], 'notsoFreshList': [], 'closeList': [], 'okError': 0}
    max = 1
    i = 1
    okError = 1000

    def __init__(self, config, fresh):
        self.log = Core.log
        if not self.exiting:
            self.m = Core.m
            print("Select the app window in the taskbar and then the app")
            self.max =
            self.key_confirm()
            self.setup()
            self.appList = self.cordinateList
            if fresh:
                print("Ga verder met bestaande wallet")
                self.max = 3
                self.key_confirm()
                self.setup()
                self.freshList = self.cordinateList
                print("Select all the numbers on the pincode aapp")
                self.max = 10
                self.key_confirm()
                self.setup()
                self.pincodeList = self.cordinateList
                print("Select multicoin wallet en het passphrase text veldt en de bevestegingsknop")
                self.max = 2
                self.key_confirm()
                self.setup()
                self.notsoFreshList = self.cordinateList
                pc.copy(self.defaultWallet)
                pyautogui.hotkey('ctrl', 'v')
                print("Ga verder")
                self.max = 1
                self.key_confirm()
                self.setup()
                self.notsoFreshList.extend(self.cordinateList)
                print("Selecteer home en heropen de app")
                self.max = 1
                self.key_confirm()
                self.setup()
                self.notsoFreshList.extend(self.cordinateList)
            else:
                print("Select all the numbers on the pincode aapp")
                self.max = 10
                self.key_confirm()
                self.setup()
                self.pincodeList = self.cordinateList
            print("select multicoin wallet ")
            self.max = 5
            self.key_confirm()
            self.setup()
            self.startList = self.cordinateList
            print("Select the prhase field, paste btn and confirm button")
            self.max = 3
            self.key_confirm()
            self.setup()
            self.mainList = self.cordinateList
            print("Sluit de app af")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.closeList = self.cordinateList
            print("Selecteer de home knop IN PORTRET MODUS")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.homeList = self.cordinateList
            if not fresh:
                self.cashList = self.startList[0]
            else:
                self.cashList = self.notsoFreshList[3]
            self.pasteList = self.mainList[1]
            self.okList = self.mainList[2]
            self.okError = self.mainList[2][1] + (self.mainList[2][1] / 100) * 5.264
            print("Selecteer de linker boven hoek en de rechter onderhoek van het volgende")
            print("Selecteer het venster")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.window_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0],
                                  self.cordinateList[1][1]]
            print("Selecteer de hoeken van het venster in portret modus ")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.window_portrait = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0],
                                    self.cordinateList[1][1]]
            print("Selecteer de error boodschap")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.error_region = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0],
                                 self.cordinateList[1][1]]
            print("Selecteer waar de prijs komt te staan")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.check_coins = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0],
                                self.cordinateList[1][1]]
            print("Selecteer de wallet naam")
            self.max = 2
            self.key_confirm()
            self.setup()
            self.check_wallet_name = [self.cordinateList[0][0], self.cordinateList[0][1], self.cordinateList[1][0],
                                      self.cordinateList[1][1]]
            self.config = configparser.ConfigParser()
            if not fresh:
                self.configDict = {'mainList': self.mainList, 'startList': self.startList,
                                   'appList': self.appList, 'pincodeList': self.pincodeList, 'cashList': self.cashList,
                                   'okList': self.okList, 'pasteList': self.pasteList, 'closeList': self.closeList,
                                   'homeList': self.homeList,
                                   'okError': self.okError}
            else:
                self.configDict = {'mainList': self.mainList, 'startList': self.startList,
                                   'appList': self.appList, 'pincodeList': self.pincodeList, 'cashList': self.cashList,
                                   'okList': self.okList, 'pasteList': self.pasteList, 'closeList': self.closeList,
                                   'homeList': self.homeList,
                                   'freshList': self.freshList, 'notsoFreshList': self.notsoFreshList,
                                   'okError': self.okError}
            self.config['cord'] = self.configDict
            self.config['region'] = {'window_region': self.window_region, 'window_portrait': self.window_portrait,
                                     'error_region': self.error_region, 'check_coins': self.check_coins,
                                     'check_wallet_name': self.check_wallet_name}
            with open(config, 'w') as configfile:
                self.config.write(configfile)
            configfile.close()
            print("Setup is nu klaar")
        else:
            sys.exit()

    def setup(self):
        with mouse.Listener(on_click=self.on_click) as m:
            m.join()

    def key_confirm(self):
        with keyboard.Listener(on_press=self.on_press) as k:
            k.join()

    def on_press(self, key):
        if key == Key.space:
            self.running = not self.running
            self.cordinateList = []
            self.i = 1
            return False
        elif key == Key.esc:
            self.exiting = True
            return False

    def on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.left:
            if self.i <= self.max and self.running:
                print([x, y])
                self.cordinateList.append([x, y])
                self.i += 1
            else:
                self.running = not self.running
                return False

    def enterPin(self, pin):
        for p in pin:
            if self.running:
                i = int(p)
                self.m.x = self.pincodeList[i][0]
                self.m.y = self.pincodeList[i][1]
                self.m.mouseAction()
                time.sleep(2)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-cf', '--configfile', required=True, type=str,
                        help="Het pad naar de cordinaten bestand gemaakt met setup_wizard.py")
    parser.add_argument('-R', '--completereinstall', required=False, action='store_true')
    args = parser.parse_args()
    SetupWizard(args.configfile, args.completereinstall)