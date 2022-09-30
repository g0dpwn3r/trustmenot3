import json
import sys
import time
import configparser
import pyperclip as pc
import functools
import pyautogui
from pynput import keyboard

from Inc import Database
from Inc import Excel
from Inc import Mouse
from Inc import Graphics
from Inc import SetupWizard
from Inc import GenDB

class Bot:

    data = None
    db = None
    xl = None
    m = None
    g = None
    l = None
    corList = [[699, 372], [1772, 314], [817, 620]]
    resetList = [[933, 735], [1294, 966], [614, 206], [1788, 105], [962, 932], [557, 241]]
    startList = [[1294, 966], [614, 206], [1788, 105], [962, 932], [557, 241]]
    appList = [1633, 230]
    pincodeList = [[940, 950], [758, 758], [944, 757], [1127, 756], [757, 824], [936, 818], [1132, 823], [1129, 826], [937, 886], [1136, 893]]
    cashList = [1294, 966]
    pasteList = [699, 372]
    okList = [817, 620]
    running = True
    exiting = False
    dataType = ""
    saveFile = ""
    walletname = ""
    walletamount = ""
    walletfile = ""
    res = ""
    pin = ""
    i = 1
    it = 8000
    t = 0



    def __init__(self, dataType, host, user, password, database, saveFile, collum, t, filename, res, walletfile, limit, resumenumber, pin, it, configfile, ft, ndb):
        self.dataType = dataType
        self.m = Mouse.Mouse()
        self.saveFile = saveFile
        self.res = res
        self.t = t
        self.pin = list(pin)
        self.g = Graphics.Graphics()
        if dataType == "mysql":
            if ndb:
                if filename:
                    self.gendb = GenDB.GenDB(host, user, password, database, filename, res)
                else:
                    print("You must provide a excelfile")
        if ft:
            self.setup = SetupWizard.SetupWizard()
        if it:
            self.it = it
        if limit:
            self.l = limit
        if resumenumber:
            self.i = resumenumber
        if self.res:
            self.resume()
        if configfile:
            self.config = configparser.ConfigParser()
            self.read_config(configfile)
        else:
            print("Using default cordinates")

        if self.dataType == "mysql":
            self.db = Database.Database(host, user, password, database)
            self.db.get_data_count()
            self.startApp()
            self.mainMysql()
        elif self.dataType == 'excel':
            self.walletfile = walletfile
            if not self.walletfile:
                print("Voor excel wallet file geven")
                sys.exit()
            self.xl = Excel.Excel(filename, collum)
            self.xl.loadXL()
            self.startApp()
            with keyboard.Listener(on_press=self.on_press) as l:
                self.mainXL()
                l.join()
        else:
            print("Geen geldig data type")

    def mainMysql(self):
        while self.i <= int(self.db.count[0]):
            if self.l != None:
                if self.i >= self.l:
                    break
            for cor in self.corList:
                if self.g.checkCrashed():
                    time.sleep(5)
                    self.startApp()
                    self.mainMysql()
                if self.exiting:
                    break
                if self.running:
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.pasteList), True):
                        pc.copy(str(self.db.get_data_row(self.i)).replace(',' , '').replace('(', '').replace(')', '').replace("'", ''))
                    elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.okList), True):
                        print(self.g.compareImage())
                        if "Error:" not in self.g.checkError():
                            if self.g.compareImage() > self.it:
                                self.resetWallet()
                                time.sleep(self.t)
                    self.m.mouseAction()
                    self.save_data()
                    self.i += 1

    def mainXL(self):
        for i, d in enumerate(self.xl.data[self.i:]):
            if self.exiting:
                break
            if self.l != None:
                if self.i >= self.l:
                    break
            for cor in self.corList:
                if self.g.checkCrashed():
                    time.sleep(5)
                    self.startApp()
                    self.mainMysql()
                if self.exiting:
                    break
                if self.running:
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.pasteList), True):
                        pc.copy(str(d).replace("'", '').replace('[', '').replace(']', ''))
                    elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.okList), True):
                        print(self.g.compareImage())
                        if "Error:" not in self.g.checkError():
                            if self.g.compareImage() > self.it:
                                self.resetWallet()
                                time.sleep(self.t)
                    self.m.mouseAction()
                    self.save_data()
                else:
                    time.sleep(1)

    def read_config(self, file):
        if self.config.read(file):
            self.config.read(file)
            for section in self.config.sections():
                if section == 'cord':
                    for k, v in self.config.items(section):
                        v = json.loads(v)
                        if k == 'mainlist':
                            self.corList = v
                        elif k == 'resetlist':
                            self.resetList = v
                        elif k == 'startlist':
                            self.startList = v
                        elif k == 'applist':
                            self.appList = v
                        elif k == 'pincodelist':
                            self.pincodeList = v
                        elif k == 'cashlist':
                            self.cashList = v
                        elif k == 'oklist':
                            self.okList = v
                        elif k == 'pastelist':
                            self.pasteList = v
                        else:
                            print("Config corupted")
                elif section == 'region':
                    for k, v in self.config.items(section):
                        if k == 'window_region':
                            self.g.window_region = v
                        elif k == 'error_region':
                            self.g.error_region = v
                        elif k == 'check_coins':
                            self.g.check_coins = v
                        elif k == 'check_wallet_name':
                            self.g.check_wallet_name = v
                        else:
                            print("Corupted config file !")
        else:
            return False

    def save_data(self):
        with open(self.saveFile, 'w') as f:
            f.write(str(self.i))
        f.close()

    def resume(self):
        with open(self.res, 'r') as f:
            self.i = int(f.read())
        f.close()

    def savewallet(self):
        with open(self.walletfile, 'w') as f:
            f.write(self.walletname)
        f.close()

    def on_press(self, key):
        if key == keyboard.Key.esc:
            self.exiting = True
            return False
        if key == keyboard.Key.space:
            self.running = not self.running

    def resetWallet(self):
        time.sleep(self.t)
        for cor in self.resetList:
            if self.exiting:
                break
            if self.running:
                self.m.x = cor[0]
                self.m.y = cor[1]
                if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.cashList), True):
                    if self.g.checkCoins() != 0:
                        print("Hij heeft buit !")
                        self.walletname = self.g.checkwalletName()
                        self.savewallet()
                self.m.mouseAction()
            else:
                time.sleep(1)

    def startApp(self):
        self.m.x = self.appList[0]
        self.m.y = self.appList[1]
        self.m.mouseAction()
        time.sleep(10)
        self.enterPin()
        time.sleep(self.t)
        for cor in self.startList:
            if self.exiting:
                break
            self.m.x = cor[0]
            self.m.y = cor[1]
            print(self.m.x, self.m.y)
            self.m.mouseAction()
            time.sleep(self.t)

    def enterPin(self):
        for p in self.pin:
            i = int(p)
            self.m.x = self.pincodeList[i][0]
            self.m.y = self.pincodeList[i][1]
            self.m.mouseAction()
            time.sleep(self.t)

