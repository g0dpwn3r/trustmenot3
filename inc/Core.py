import Database
import Excel
import Log
import GenDB
import Graphics
import Mouse
import SetupWizard
import ThreadLogger

import random
import os
import json
import threading
import logging
import functools
import winsound
import sys
import time
import configparser
import pyautogui
import gc

from inspect import currentframe, getframeinfo
from pynput import keyboard
from pynput.keyboard import Key

import pyperclip as pc

class Core(Log.Log):
    data = None
    db = None
    xl = None
    m = None
    g = None
    l = None
    verbose = None
    thread = None
    threadlog = None
    log = None
    GenDB = None
    setup = None
    config = None
    corList = [[1296, 787], [2525, 738], [1605, 1052]]
    startList = [[2031, 1475], [1316, 642], [2534, 509], [1653, 1410], [1218, 613]]
    appList = [2394, 605]
    closeList = [1790, 1159]
    HomeList = [1790, 1159]
    pincodeList = [[1601, 1154], [1534, 969], [1605, 957], [1693, 957], [1524, 1017], [1626, 1010], [1686, 1016],
                   [1530, 1080], [1629, 1085], [1699, 1077]]
    cashList = [2031, 1475]
    pasteList = [1296, 787]
    okList = [1605, 1052]
    deleteList = []
    freshList = [[1535, 1416], [702, 1343], [1637, 1444]]
    notsoFreshList = [[1263, 642], [1192, 772], [1453, 1055], [1601, 837], [1904, 483], [1977, 768]]
    window_portrait = [1429, 125, 2407, 1783]
    window_region = [630, 376, 2646, 1530]
    error_region = [653, 904, 1587, 989]
    check_coins = [1510, 517, 1717, 579]
    check_wallet_name = [1517, 585, 1718, 633]
    running = True
    direct = False
    length24 = False
    exiting = False
    Ndb = False
    ft = False
    window_title = ""
    sentence = ""
    database = ""
    host = ""
    password = ""
    user = ""
    dataType = ""
    saveFile = ""
    walletname = ""
    walletamount = ""
    walletfile = ""
    res = ""
    pin = ""
    configfile = ""
    defaultWallet = "blame timber lock trip wrist decide erode door nest market barrel unique"
    defaultWallet2 = "must sweet sell guess bacon phrase nuclear grunt desert midnight arena above"
    i = 1
    ir = 1
    bst = 12
    t1 = 0.2
    t2 = 1.5
    okError = 1104.6
    it = 55000
    t = 0
    port = 0
    flushamount = 500

    def __init__(self, args):
        super(Core, self).__init__()
        Core.log = self.log = super(Core, self)
        self.dataType = args.datatype
        self.host = args.host
        self.password = args.password
        self.port = args.port
        self.database = args.database
        self.saveFile = args.savefile
        self.res = args.resume
        self.secure = args.secure
        self.cnum = args.countdown
        self.t1 = args.timer1
        self.t2 = args.timer2
        self.newphone = args.newphone
        self.length24 = args.length24
        self.ft = args.firstime
        self.GenDB = args.genDB
        self.direct = args.direct
        self.window_title = args.window_title
        self.Ndb = args.newdatabase
        self.pin = list(args.pin)
        Core.verbose = self.verbose = args.verbose
        self.configfile = args.configfile
        Core.flushamount = self.flushamount = args.flush

        if self.ft and not self.direct:
            self.setup = SetupWizard.SetupWizard(self.configfile, self.window_title)

        Core.db = self.db = Database.Database(args.host, args.user, args.password, args.database, args.port)

        if self.GenDB:
            self.thread = threading.Thread(target=GenDB.GenDB, args=(
                args.host, args.user, args.password, args.database, args.port, args.excelfile, args.excelcol, self.length24, self.Ndb))
            self.threadlog = ThreadLogger.ThreadLogger(self.thread.name)
            self.thread.daemon = True
            self.thread.start()
            self.threadlog.start(self.thread.name)
            if self.Ndb and self.newphone and not self.direct:
                i = 35
                self.countdown(i)

        self.m = Mouse.Mouse()

        time.sleep(self.t2)

        if args.thres1:
            self.it1 = args.thres1
        if args.thres2:
            self.it2 = args.thres2
        if args.bthres:
            self.bst = args.bthres
        if args.limit:
            self.l = args.limit
        if args.resumenumber:
            self.i = args.resumenumber
        if self.res:
            self.resume()
        if self.configfile:
            self.config = configparser.ConfigParser()
            Core.config = self.config
            self.read_config(args.configfile)
        else:
            self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "Kan config file niet laden (configfile) %s", (self.configfile), None)
        if self.secure:
            del (self.corList[1])

        self.g = Graphics.Graphics(self.window_region, self.error_region, self.check_coins, self.check_wallet_name, self.window_portrait, self.window_title)
        self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Graphics initialized"
                  "(window_region)"
                  "(X1: %d. Y1: %d. X2: %d. Y2: %d), "
                  "(error_region)"
                  "(X1: %d. Y1: %d. X2: %d. Y2: %d),"
                  "(check_coins)"
                  "(X1: %d, Y1: %d. X2: %d. Y2: %d)"
                  "(check_wallet_name)"
                  "(X1: %d, Y1: %d. X2: %d. Y2: %d)", (self.g.window_region[0], self.g.window_region[1],
                                                       self.g.window_region[2], self.g.window_region[3],
                                                       self.g.error_region[0], self.g.error_region[1],
                                                       self.g.error_region[2], self.g.error_region[3],
                                                       self.g.check_coins[0], self.g.check_coins[1],
                                                       self.g.check_coins[2], self.g.check_coins[3],
                                                       self.g.check_wallet_name[0], self.g.check_wallet_name[1],
                                                       self.g.check_wallet_name[2], self.g.check_wallet_name[3]), None,
                  None)
        with keyboard.Listener(on_press=self.on_press) as k:
            if self.dataType == "mysql":
                if args.countdown:
                    self.countdown(self.cnum)
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Counting down (countdown) %r", [args.countdown], None, None)
                if args.newphone:
                    self.g.testSchreenshot('img/bluestacks_error.png', self.g.window_region)
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Setting up new phone (newphone) %r", [args.newphone], None, None)
                if not args.direct:
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Starting app (direct) %r", [args.direct], None, None)
                    self.startApp()

                self.db.get_data_count()
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Counting data", None, None)
                self.g.checkImage()
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Checking Image", None, None)
                self.mainMysql()
                self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Starting mysql loop", None, None)
            elif self.dataType == 'excel':
                self.walletfile = args.walletfile
                if not self.walletfile:
                    self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Geen walletfile gevonden (walletfile) %s", self.walletfile, None)
                    sys.exit()
                self.xl = Excel.Excel(args.excelfile, args.excelcol)
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Loading excel file", None, None)
                self.xl.loadXL()
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Excel file loaded", None, None)
                if args.countdown:
                    self.countdown(self.cnum)
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Counting down (countdown) %r", [args.countdown], None)
                if args.newphone:
                    self.g.testSchreenshot('img/bluestacks_error.png', self.g.window_region)
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Setting up new phone (newphone) %r", [args.newphone], None)

                if not args.direct:
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Starting app (direct) %r", [args.direct], None)
                    self.startApp()

                self.g.checkImage()
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Checking Image", None, None)
                self.mainXL()
                self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Starting excel loop", None, None)
            else:
                self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Invalid datatype (dataType) %s", self.dataType, None)
        k.join()



    def read_config(self, file):
        if self.config.read(file):
            self.config.read(file)
            for section in self.config.sections():
                if section == 'cord':
                    for k, v in self.config.items(section):
                        v = json.loads(v)
                        if k == 'mainlist':
                            Core.corList = self.corList = v
                        elif k == 'resetlist':
                            Core.resetList = self.resetList = v
                        elif k == 'startlist':
                            Core.startList = self.startList = v
                        elif k == 'applist':
                            Core.appList = self.appList = v
                        elif k == 'pincodelist':
                            Core.pincodeList = self.pincodeList = v
                        elif k == 'cashlist':
                            Core.cashList = self.cashList = v
                        elif k == 'oklist':
                            Core.okList = self.okList = v
                        elif k == 'pastelist':
                            Core.pasteList = self.pasteList = v
                        elif k == 'freshlist':
                            Core.freshList = self.freshList = v
                        elif k == 'notsofreshlist':
                            Core.notsoFreshList = self.notsoFreshList = v
                        elif k == 'okerror':
                            Core.okError = self.okError = v
                        elif k == 'closelist':
                            Core.closeList = self.closeList = v
                        elif k == 'homelist':
                            Core.HomeList = self.HomeList = v
                        elif k == 'deletelist':
                            Core.deleteList = self.deleteList = v
                        else:
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Key %s doesnt exists", k, None)
                elif section == 'region':
                    for k, v in self.config.items(section):
                        v = json.loads(v)
                        if k == 'window_region':
                            Core.window_region = self.window_region = tuple(v)
                        elif k == 'window_portrait':
                            Core.window_portrait = self.window_portrait = tuple(v)
                        elif k == 'error_region':
                            Core.error_region = self.error_region = tuple(v)
                        elif k == 'check_coins':
                            Core.check_coins = self.check_coins = tuple(v)
                        elif k == 'check_wallet_name':
                            Core.check_wallet_name = self.check_wallet_name = tuple(v)
                        else:
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Key %s doesnt exists", k, None)
        else:
            return False

    def reloadValues(self, displacement):
        self.corList = self.calc_list(self.corList, displacement)
        self.resetList = self.calc_list(self.resetList, displacement)
        self.startList = self.calc_list(self.startList, displacement)
        self.appList = self.calc_list(self.appList, displacement)
        self.pincodeList = self.calc_list(self.pincodeList, displacement)
        self.freshList = self.calc_list(self.freshList, displacement)
        self.notsoFreshList = self.calc_list(self.notsoFreshList, displacement)
        self.closeList = self.calc_list(self.closeList, displacement)
        self.HomeList = self.calc_list(self.HomeList, displacement)

        self.okError = [(self.okError[0] - displacement[0]), (self.okError[1] - displacement[1])]
        self.cashList = [(self.cashList[0] - displacement[0]), (self.cashList[1] - displacement[1])]
        self.okList = [(self.okList[0] - displacement[0]), (self.okList[1] - displacement[1])]
        self.pasteList = [(self.pasteList[0] - displacement[0]), (self.pasteList[1] - displacement[1])]
   

    def calc_list(self, list, disp):
        recalculated = []
        for l in list:
            recalculated.append([(l[0] - disp[0]), (l[1] - disp[1])])
        return recalculated

    def calc_list_positive(self, list, disp):
        recalculated = []
        for l in list:
            recalculated.append([(l[0] + disp[0]), (l[1] + disp[1])])
        return recalculated

    def mainLoop(self, i=0, d=False):
        for cor in self.corList:
            if self.exiting:
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Exiting from MainLoop (exiting) %r", [self.exiting], None)
                sys.exit()
            if self.l:
                if self.i >= self.l:
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Limit reached (i) %d, (l) %d", (self.i, self.l), None)
                    sys.exit()

            if self.running:
                if self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "ChrashDetection (all conditions are) %r",
                              [not self.g.checkCrashed(self.it2, self.window_region) or not self.g.checkBlack()
                               or not self.g.checkState() or not self.g.checkPin(self.it2)], None)
                    if not self.g.checkCrashed(self.it2, self.window_region) or not self.g.checkBlack() or not self.g.checkState() or not self.g.checkPin(
                            self.it1):
                        if self.g.compareImage(self.it1):
                            time.sleep(self.t1)
                            self.resetWallet()
                            self.g.checkImage()
                            break
                        self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                                  "Length of sentence (length24) %r", [self.length24], None)
                        if not self.length24:
                            self.ir = random.randrange(self.i, self.db.count[0], 25)
                            self.sentence = str(tuple(self.db.get_data_row(self.ir))).strip("(',)")
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Short sentence password: %s", self.sentence, None)

                        else:
                            self.sentence = str(self.db.get_data_row_24(self.i)).strip("(',)")
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Long sentence password: %s self.ir is %d", (self.sentence, self.ir), None)

                        self.m.x = cor[0]
                        self.m.y = cor[1]
                        if not self.secure:
                            if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.pasteList), True):
                                if (not i and not d):
                                    pc.copy(
                                        str(self.sentence))
                                    self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Coppied password to clipboard", None, None)
                                else:
                                    self.sentence = str(d).strip("[]'")
                                    pc.copy(self.sentence)
                                    self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Coppied password to clipboard", None, None)
                            elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.okList), True):
                                if not self.l and not i and not d:
                                    self.save("Core", logging.CRITICAL, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Tying password %d of %s", (self.i, self.db.count[0]), None)
                                elif not self.l and i and d:
                                    self.save("Core", logging.CRITICAL, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Tying password %d of %d", (self.i, len(self.xl.data)), None)
                                elif self.l and not i and not d:
                                    self.save("Core", logging.CRITICAL, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Tying password %d of %d", (self.i, self.l), None)
                                else:
                                    self.save("Core", logging.CRITICAL, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Tying password %d of %d", (self.i, len(self.xl.data)), None)
                                self.i += 1
                                self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                          getframeinfo(currentframe()).lineno,
                                          "Check error msg (CheckError) %r", ["Error:" in self.g.checkError()], None)
                                self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                          getframeinfo(currentframe()).lineno,
                                          "Check error msg (CheckError) %r",
                                          ["Invalid" in self.g.checkError()], None)
                                if "Error:" in self.g.checkError() or "Invalid" in self.g.checkError():
                                    self.m.y = self.okError
                                if not "Error importing keystore" in self.g.checkError():
                                    self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Checking for new wallet (CompareImage) %r",
                                              [self.g.compareImage(self.it1)], None)
                            else:
                                self.m.mouseAction(self.t1)
                                self.save_data()
                        else:
                            if functools.reduce(lambda x, y: x and y,
                                                map(lambda p, q: p == q, cor, self.corList[0]),
                                                True):
                                if not i and not d:
                                    pyautogui.hotkey('ctrl', 'a')
                                    pc.copy(self.sentence)
                                    pyautogui.hotkey('ctrl', 'v')
                                    self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Coppied password to clipboard", None, None)
                                else:
                                    pyautogui.hotkey('ctrl', 'a')
                                    pc.copy(str(d).strip("[]'"))
                                    pyautogui.hotkey('ctrl', 'v')
                                    self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno,
                                              "Coppied password to clipboard", None, None)
                            else:
                                self.m.mouseAction(self.t1)
                                self.save_data()
                    else:
                        self.resetApp()

    def resetApp(self):
        self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Restarting app", None, None)
        time.sleep(self.t2)
        self.closeApp()
        time.sleep(self.t2)
        self.startApp()

    def mainMysql(self):
        if self.i <= int(self.db.count[0]):
            self.mainLoop()

    def mainXL(self):
        for i, d in enumerate(self.xl.data[self.i:]):
            self.mainLoop(i, d)

    def save_data(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Saved data to (saveFile) %s, (Index) %d", (self.saveFile, self.i), None)
        with open(self.saveFile, 'w') as f:
            f.write(str(self.i))
        f.close()

    def resume(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Resume data to (resumeFIle) %s, (Index) %d", (self.res, self.i), None)
        with open(self.res, 'r') as f:
            self.i = int(f.read())
        f.close()

    def savewallet(self):
        self.save("Core:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Saved wallet data to (walletFile) %s, (Index) %d", (self.walletfile, self.i), None)
        with open(self.walletfile, 'w') as f:
            f.write(self.walletname)
        f.close()

    def printWalletInfo(self):
        self.db.get_data_count()
        walletInfo = list(self.db.get_wallet_info())
        if walletInfo:
            self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "Van alle %d zinnen zijn er %d goed", (self.db.count[0], len(walletInfo)), None)
            for w in walletInfo:
                print(w)
                self.save("Core:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "De volgende wallet is gevallen\n "
                          "(walletID): %d\n"
                          "(walletName): %s\n"
                          "(walletAmount: %d\n"
                          "(woordenID): %d\n"
                          "(l_woordenID): %d\n"
                          "(zinnenID): %d", (w[0], w[1], w[2], w[3], 0, w[4]), None)

    def resetWallet(self):
        self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Er is een nieuwe wallet gevonden", None, None)
        time.sleep(self.t2 + 5)
        if self.pin and self.g.checkPin(self.it2):
            self.enterPin()
        for cor in self.startList:
            if self.exiting:
                break
            if self.running:
                if self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Checkbalck = %s, CheckPin = %s, checkState = %s",
                              (self.g.checkBlack(), self.g.checkPin(self.it2), self.g.checkState()), None)
                    if not self.g.checkCrashed(self.it2, self.window_region) and not self.g.checkBlack() and not self.g.checkPin(self.it2) and not self.g.checkState():
                        if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.startList[0]), True):
                            if self.g.checkCoins() != 0:
                                self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                          getframeinfo(currentframe()).lineno,
                                          "Hij heeft buit de hoeveelheid is %d", self.walletamount, None)

                                winsound.Beep(1200, 500)
                            self.save("Core:", logging.ERROR, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Er zit niks in", None, None)
                            pyautogui.scroll(50)
                            self.walletname = self.g.checkwalletName()
                            self.walletamount = self.g.checkCoins()
                            if self.dataType == "mysql":
                                if not self.length24:
                                    self.save("Core:", logging.DEBUG, getframeinfo(currentframe()).lineno, super().filepath,
                                              "Condition is %r", [
                                                  self.db.get_word_id(self.sentence) and self.db.get_sent_id(
                                                      self.sentence)], None)
                                    if self.db.get_word_id(self.sentence) and self.db.get_sent_id(self.sentence):
                                        woordenID = self.db.get_word_id(self.sentence)
                                        zinnenID = self.db.get_sent_id(self.sentence)
                                        self.db.save_wallet(self.walletname, self.walletamount, woordenID, zinnenID)
                                        self.save("Core::", logging.DEBUG, os.path.basename(__file__),
                                                  getframeinfo(currentframe()).lineno,
                                                  "wallet toegevoegd aan de lijst", None, None)
                                        self.printWalletInfo()
                                    else:
                                        self.save("Core:", logging.ERROR, os.path.basename(__file__),
                                                  getframeinfo(currentframe()).lineno,
                                                  "Sorry maar %s staat niet in de database", (self.sentence), None)
                                else:
                                    if self.db.get_word_id_24(self.sentence) and self.db.get_sent_id_24(self.sentence):
                                        woordenID = ' '.join(map(str, self.db.get_word_id_24(self.sentence))).strip('(,)')
                                        zinnenID = ' '.join(map(str, self.db.get_sent_id_24(self.sentence)))
                                        self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                                                  "(woordenID) %d, (zinnenID) %d", (woordenID, zinnenID), None)
                                        self.db.save_wallet(self.walletname, self.walletamount, woordenID, zinnenID)
                                        self.save("WalletInfo:", logging.DEBUG, os.path.basename(__file__),
                                                  getframeinfo(currentframe()).lineno, "wallet toegevoegd aan de lijst",
                                                  None, None)
                                        self.printWalletInfo()
                            else:
                                self.savewallet()
                                self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                                  getframeinfo(currentframe()).lineno,
                                          "Wallet saved", None, None)
                        else:
                            self.m.x = cor[0]
                            self.m.y = cor[1]
                            self.m.mouseAction(self.t1)
                            self.g.checkImage()
                            time.sleep(self.t2)
                    else:
                        self.resetApp()
                else:
                    self.resetApp()

    def countdown(self, count):
        for i in range(count, 0, -1):
            time.sleep(1)
            print("Counting down from {} still {} seconds left".format(count, i))

    def closeApp(self):
        time.sleep(self.t2)
        self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                              getframeinfo(currentframe()).lineno, "CLosing app", None,
                  None)
        for i, cor in enumerate(self.closeList):
            if self.exiting:
                sys.exit()
            if self.running:
                if i < 1:
                    if not self.g.checkLandscape():
                        self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                                  "CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s",
                                  (self.g.checkCrashed((self.it2 - 1500), self.window_portrait), not self.g.checkBlack(),
                                   self.g.checkPin(self.it2), self.g.checkState()), None)
                        if self.g.checkCrashed(self.it2,
                                               self.window_portrait) and not self.g.checkBlack() and self.g.checkState():
                            self.m.x = cor[0] - (cor[0]/100)*27.5

                    else:
                        self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                  getframeinfo(currentframe()).lineno,
                                  "CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s",
                                  (
                                  self.g.checkCrashed(self.it2, self.window_region), not self.g.checkBlack(),
                                  self.g.checkPin(self.it2), self.g.checkState()), None)
                        if self.g.checkCrashed(self.it2,
                                               self.window_region) and not self.g.checkBlack() and self.g.checkState():
                            self.m.x = cor[0]
                else:
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    time.sleep(self.t2 + (self.t2)*2)
                    self.m.mouseAction(self.t1)

    def startApp(self):
        self.save("Appcontroll:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "starting app", None,
                  None)
        time.sleep(self.t2)
        if self.g.checkBluestacks(self.it1):
            self.m.x = self.appList[0][0]
            self.m.y = self.appList[0][1]
            self.m.mouseAction(self.t1)
            time.sleep(self.bst)
        if self.newphone:
            self.delete_app_data()
        self.g.testSchreenshot('img/chrashed.png', self.window_region)
        self.g.testSchreenshot('img/chrashed_port.png', self.window_portrait)
        if not self.g.checkLandscape():
            self.m.x = self.appList[1][0] - (self.appList[1][0] / 100) * 17.40
        else:
            self.m.x = self.appList[1][0]
        self.m.y = self.appList[1][1]
        self.m.mouseAction(self.t2)
        self.g.testSchreenshot('img/pin.png', self.window_portrait)
        if not self.newphone:
            if self.g.checkPin(self.it2):
                self.enterPin()
            else:
                if not self.g.checkLandscape():
                    self.m.x = self.appList[1][0] - (self.appList[1][0] / 100) * 33.75
                else:
                    self.m.x = self.appList[1][0]
                self.m.y = self.appList[1][1]
                self.m.mouseAction(self.t1)

        time.sleep(self.t2)
        if self.newphone:
            self.initPhone()
        if self.g.checkPin(self.it2):
            self.enterPin()
        if self.g.checkPin(self.it2):
            self.enterPin()
        for cor in self.startList:
            time.sleep(self.t2)
            if self.exiting:
                sys.exit()
            if self.running:
                if self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s",
                              (self.g.checkCrashed(self.t2, self.window_region), not self.g.checkBlack(),
                               not self.g.checkPin(self.it2), self.g.checkState()), None)
                    if not self.g.checkCrashed(self.it2, self.window_region) and not self.g.checkBlack() and self.g.checkState():
                        self.m.x = cor[0]
                        self.m.y = cor[1]
                        self.m.mouseAction(self.t1)
                    else:
                        self.resetApp()
                else:
                    self.resetApp()

    def enterPin(self):
        for p in self.pin:
            if self.exiting:
                sys.exit()
            if self.running:
                if not self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s",
                              (self.g.checkCrashed((self.it2 - 15000), self.window_portrait), not self.g.checkBlack(), self.g.checkPin(self.it2), self.g.checkState()), None)
                    if not self.g.checkCrashed((self.it2 - 15000), tuple(self.window_portrait)) and not self.g.checkBlack() and self.g.checkPin(self.it2) and self.g.checkState():
                        i = int(p)
                        self.m.x = self.pincodeList[i][0]
                        self.m.y = self.pincodeList[i][1]
                        self.m.mouseAction(self.t1)

    def initPhone(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "De telefoon nu opnieuw instellen", None, None)
        for cor in self.freshList:
            if self.exiting:
                sys.exit()
            if self.running:
                if self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s",
                              (not self.g.checkCrashed((self.it2 - 15000), self.window_region), not self.g.checkBlack(),
                               self.g.checkPin(self.it2), self.g.checkState()), None)
                    if not self.g.checkCrashed((self.it2 - 15000), tuple(self.window_region)) and not self.g.checkBlack() and self.g.checkState():
                        self.m.x = cor[0]
                        self.m.y = cor[1]
                        time.sleep(self.t2)
                        self.m.mouseAction(self.t1)
                    else:
                        self.resetApp()
                else:
                    self.resetApp()

        time.sleep(self.t2 + (self.t2*2))
        if self.pin and self.g.checkPin(self.it2):
            self.enterPin()
        time.sleep(self.t2)
        if self.pin and self.g.checkPin(self.it2):
            self.enterPin()
        time.sleep(self.t2 + (self.t2 * 2))
        for i, cor in enumerate(self.notsoFreshList):
            if self.exiting:
                sys.exit()
            if self.running:
                if self.g.checkLandscape():
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Test loop: CehckChrashed = %s, Checkbalck = %s, CheckPin = %s, checkState = %s, it2 = %d",
                              (not self.g.checkCrashed((self.it2 - 15000), self.window_region), not self.g.checkBlack(),
                               not self.g.checkPin((self.it2 - 15000)), self.g.checkState(), (self.it2 - 15000)), None)
                    if not self.g.checkCrashed((self.it2 - 15000), self.window_region) and not self.g.checkBlack() and self.g.checkPin((
                            self.it2 - 15000)) and self.g.checkState():
                        if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.notsoFreshList[2]),
                                            True):
                            time.sleep(self.t2 + (self.t2 * 2))
                            self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                                      "Copiying Password: (sentence) %s", (self.defaultWallet), None)
                            pc.copy(self.defaultWallet.strip(',()'))
                            time.sleep(self.t2 + (self.t2*2))
                            self.m.x = self.pasteList[0]
                            self.m.y = self.pasteList[1]
                            self.m.mouseAction(self.t1)
                        elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.notsoFreshList[3]),
                                              True):
                            time.sleep(self.t2)
                            self.m.x = cor[0]
                            self.m.y = cor[1]
                            self.m.mouseAction(self.t1)
                            time.sleep(self.t2 + (self.t2*4))
                            if not self.g.checkLandscape():
                                for homecor in self.HomeList:
                                    self.m.x = homecor[0]
                                    self.m.y = homecor[1]
                                    self.m.mouseAction(self.t1)
                                    time.sleep(self.t2 + (self.t2 * 4))
                                if self.pin and self.g.checkPin(self.it2):
                                    self.enterPin()
                                time.sleep(self.t2 + (self.t2*2))
                            else:
                                for homecor in self.HomeList:
                                    self.m.x = homecor[0]
                                    self.m.y = homecor[1]
                                    self.m.mouseAction(self.t1)
                                    time.sleep(self.t2 + (self.t2*3))
                                if self.pin and self.g.checkPin(self.it2):
                                    self.enterPin()
                                time.sleep(self.t2 + (self.t2*2))
                        else:
                            self.m.x = cor[0]
                            self.m.y = cor[1]
                            self.m.mouseAction(self.t1)
                            time.sleep(self.t2 + (self.t2*2))
                    else:
                        self.resetApp()
                else:
                    self.resetApp()

    def delete_app_data(self):
        self.log.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                      "Verwijdert de app data", None, None)

        for cor in self.deleteList:
            if self.running and not self.exiting and self.g.checkLandscape():
                if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.deleteList[0]),
                                    True):
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    self.m.mouseDown(self.t1, (self.t2 + (self.t2)*2))
                    time.sleep(self.t2)
                else:
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    self.m.mouseAction(self.t1)
                    time.sleep(self.t2)

            else:
                self.log.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Hij kan de appdata niet verwijderen op deze manier", None, None)
                sys.exit(0)

    def on_press(self, key):
        if key == Key.space:
            self.running = not self.running
            self.log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Hij neemt even  pauze (running) %r",
                          [self.running], None)
        elif key == Key.esc:
            self.exiting = True
            self.log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Hij stop ermee (exiting) %r",
                          [self.exiting], None)
            stop = threading.Event()
            stop.set()
            if (not stop.is_set()):
                print("Shutting down !")
            gc.collect()
            sys.exit(0)

    def __del__(self):
        stop = threading.Event()
        stop.set()
        if (not stop.is_set()):
            print("Shutting down !")
        gc.collect()
        sys.exit(0)