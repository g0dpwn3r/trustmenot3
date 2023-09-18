# Import Cython modules
import random
from Database cimport Database
from Excel cimport Excel
from Log cimport Log
from GenDB cimport GenDB
from Graphics cimport Graphics
from Mouse cimport Mouse
from SetupWizard cimport SetupWizard
from ThreadLogger cimport ThreadLogger

import os
import json
import threading
import logging
import time
import configparser
import sys
import functools
import pyautogui
import pyperclip as pc
import winsound

# Add Cython specific imports
from inspect import currentframe, getframeinfo
cimport cython

# Declare and initialize variables with types
cdef class Core(Log.Log):
    cdef object data
    cdef object db
    cdef object xl
    cdef object m
    cdef object g
    cdef object l
    cdef object verbose
    cdef object thread
    cdef object threadlog
    cdef object log
    cdef object GenDB
    cdef object setup
    cdef object config
    cdef list corList
    cdef list startList
    cdef list appList
    cdef list closeList
    cdef list HomeList
    cdef list pincodeList
    cdef list cashList
    cdef list pasteList
    cdef list okList
    cdef list freshList
    cdef list notsoFreshList
    cdef list window_portrait
    cdef list window_region
    cdef list error_region
    cdef list check_coins
    cdef list check_wallet_name
    cdef bint running
    cdef bint length24
    cdef bint exiting
    cdef bint Ndb
    cdef bint ft
    cdef str sentence
    cdef str database
    cdef str host
    cdef str password
    cdef str user
    cdef str dataType
    cdef str saveFile
    cdef str walletname
    cdef str walletamount
    cdef str walletfile
    cdef str res
    cdef str pin
    cdef str configfile
    cdef str defaultWallet
    cdef str defaultWallet2
    cdef int i
    cdef int ir
    cdef float t1
    cdef float t2
    cdef float okError
    cdef int portraitMode
    cdef int it
    cdef int t
    cdef int port
    cdef int flushamount

    # Constructor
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
        self.Ndb = args.newdatabase
        self.pin = list(args.pin)
        Core.verbose = self.verbose = args.verbose
        self.configfile = args.configfile
        Core.flushamount = self.flushamount = args.flush

        if self.ft:
            self.setup = SetupWizard.SetupWizard(self.configfile, self.newphone)

        Core.db = self.db = Database(args.host, args.user, args.password, args.database, args.port)

        if self.GenDB:
            self.thread = threading.Thread(target=GenDB.GenDB, args=(
                args.host, args.user, args.password, args.database, args.port, args.excelfile, args.excelcol,
                not self.newphone, self.length24, self.Ndb))
            self.threadlog = ThreadLogger.ThreadLogger(self.thread.name)
            self.thread.daemon = True
            self.thread.start()
            self.threadlog.start(self.thread.name)
            if self.Ndb:
                i = 35
                self.countdown(i)

        self.m = Mouse.Mouse()

        time.sleep(self.t2)

        if args.thres1:
            self.it1 = args.thres1
        if args.thres2:
            self.it2 = args.thres2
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

        self.g = Graphics.Graphics(self.window_region, self.error_region, self.check_coins, self.check_wallet_name)
        self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,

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
                        elif k == 'freshlist':
                            self.freshList = v
                        elif k == 'notsofreshlist':
                            self.notsoFreshList = v
                        elif k == 'okerror':
                            self.okError = v
                        elif k == 'portraitmode':
                            self.portraitMode = v
                        elif k == 'closelist':
                            self.closeList = v
                        elif k == 'homelist':
                            self.HomeList = v
                        else:
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Key %s doesnt exists", k, None)
                elif section == 'region':
                    for k, v in self.config.items(section):
                        v = json.loads(v)
                        if k == 'window_region':
                            self.window_region = v
                        elif k == 'window_portrait':
                            self.window_portrait = v
                        elif k == 'error_region':
                            self.error_region = v
                        elif k == 'check_coins':
                            self.check_coins = v
                        elif k == 'check_wallet_name':
                            self.check_wallet_name = v
                        else:
                            self.save("Core:", logging.CRITICAL, os.path.basename(__file__),
                                      getframeinfo(currentframe()).lineno,
                                      "Key %s doesnt exists", k, None)
        else:
            return False

    cdef public void mainLoop(self, int i=0, d=False):
        cdef list cor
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
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "ChrashDetection (all conditions are) %r",
                          [not self.g.checkCrashed(self.it2) or not self.g.checkBlack()
                           or not self.g.checkState() or not self.g.checkPin(self.it1)], None)
                if not self.g.checkCrashed(self.it2) or not self.g.checkBlack() or not self.g.checkState() or not self.g.checkPin(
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
                        if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.okList), True):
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
                    self.m.mouseAction(self.t1)
                    self.save_data()
                else:
                    self.resetApp()

    cdef public void resetApp(self):
    self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
              "Restarting app", None, None)
    time.sleep(self.t2)
    self.closeApp()
    time.sleep(self.t2)
    self.startApp()

    # Convert mainMysql function
    cdef public void mainMysql(self):
        if self.newphone:
            self.g.testSchreenshot('img/chrashed.png', self.window_region)
        while self.i <= int(self.db.count[0]):
            self.mainLoop()

    # Convert mainXL function
    cdef public void mainXL(self):
        cdef int i
        cdef object d
        for i, d in enumerate(self.xl.data[self.i:]):
            self.mainLoop(i, d)

    # Convert save_data function
    cdef public void save_data(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Saved data to (saveFile) %s, (Index) %d", (self.saveFile, self.i), None)
        with open(self.saveFile, 'w') as f:
            f.write(str(self.i))
        f.close()

    # Convert resume function
    cdef public void resume(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Resume data to (resumeFIle) %s, (Index) %d", (self.res, self.i), None)
        with open(self.res, 'r') as f:
            self.i = int(f.read())
        f.close()

    # Convert savewallet function
    cdef public void savewallet(self):
        self.save("Core:", logging.WARNING, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Saved wallet data to (walletFile) %s, (Index) %d", (self.walletfile, self.i), None)
        with open(self.walletfile, 'w') as f:
            f.write(self.walletname)
        f.close()
    cdef public void printWalletInfo(self):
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

    # Convert resetWallet function
    cdef public void resetWallet(self):
        self.save("Core:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "Er is een nieuwe wallet gevonden", None, None)
        time.sleep(self.t2 + 5)
        if self.pin and self.g.checkPin(self.it1):
            self.enterPin()
        for cor in self.startList:
            if self.exiting:
                break
            if self.running:
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "Checkbalck = %s, CheckPin = %s, checkState = %s",
                          (self.g.checkBlack(), self.g.checkPin(self.it1), self.g.checkState()), None)
                if not self.g.checkBlack() and not self.g.checkPin(self.it1) and self.g.checkState():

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
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    self.m.mouseAction(self.t1)
                    self.g.checkImage()
                    time.sleep(self.t2)
                else:
                    self.resetApp()

    # Convert countdown function
    cdef public void countdown(self, count):
        for i in range(count, 0, -1):
            time.sleep(1)
            print("Counting down from {} still {} seconds left".format(count, i))

    # Convert closeApp function
    cdef public void closeApp(self):
        time.sleep(self.t2)
        self.save("Core:", logging.DEBUG, os.path.basename(__file__),
                                          getframeinfo(currentframe()).lineno, "CLosing app", None,
                  None)
        i = 0
        for cor in self.closeList:
            if self.exiting:
                sys.exit()
            if self.running:
                self.m.x = cor[0]
                self.m.y = cor[1]
                self.m.mouseAction(self.t1)
        i += 1
        time.sleep(self.t2 + 3)

    # Convert startApp function
    cdef public void startApp(self):
        self.save("Appcontroll:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "starting app", None,
                  None)
        time.sleep(self.t2)
        if self.g.checkBluestacks(self.it1):
            self.m.x = self.appList[0][0]
            self.m.y = self.appList[0][1]
            self.m.mouseAction(self.t1)
        self.g.testSchreenshot('img/crashed.png', self.window_region)
        self.m.x = self.appList[1][0]
        self.m.y = self.appList[1][1]
        self.m.mouseAction(self.t2)
        if not self.newphone:
            self.g.testSchreenshot('pin.png', self.window_region)
            if self.g.checkPin(self.it1):
                self.enterPin()
            else:
                self.m.x = self.appList[1][0]
                self.m.y = self.appList[1][1]
                self.m.mouseAction(self.t1)

        time.sleep(self.t2)
        if self.newphone:
            self.initPhone()
        if self.g.checkPin(self.it1):
            self.enterPin()
        if self.g.checkPin(self.it1):
            self.enterPin()
        for cor in self.startList:
            time.sleep(self.t2)
            if self.exiting:
                sys.exit()
            if self.running:
                self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                          "ChrashDetection (checkCrashed) %r, (checkBlack) %r, (checkState) %r, (checkPing) %r (all conditions in the next if statement are) %r",
                          (self.g.checkCrashed((self.it2 + 12000)), not self.g.checkBlack(),
                           self.g.checkState(), self.g.checkPin(self.it1),
                           self.g.checkCrashed((self.it2 + 12000)) and not self.g.checkBlack() and self.g.checkState()), None)

                if self.g.checkCrashed((self.it2 + 12000)) and not self.g.checkBlack() and self.g.checkState():
                    self.m.x = cor[0]
                    self.m.y = cor[1]
                    self.m.mouseAction(self.t1)
                    if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.startList[1]),
                                        True):
                        time.sleep(self.t2)
                    else:
                        self.resetApp()

    # Convert enterPin function
    cdef public void enterPin(self):
        time.sleep(self.t2)
        for p in self.pin:
            if self.exiting:
                sys.exit()
            if self.running:
                if self.g.checkState():
                    i = int(p)
                    self.m.x = self.pincodeList[i][0]
                    self.m.y = self.pincodeList[i][1]
                    self.m.mouseAction(self.t1)

    # Convert initPhone function
    cdef public void initPhone(self):
        self.save("Core:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                  "De telefoon nu opnieuw instellen", None, None)
        for cor in self.freshList:
            if self.exiting:
                sys.exit()
            if self.running:
                self.m.x = cor[0]
                self.m.y = cor[1]
                time.sleep(self.t2)
                self.m.mouseAction(self.t1)
        time.sleep(self.t2 + 3)
        self.g.testSchreenshot('img/pin.png', self.window_region)
        if self.pin and self.g.checkPin(self.it1):
            self.enterPin()
        time.sleep(self.t2)
        if self.pin and self.g.checkPin(self.it1):
            self.enterPin()
        time.sleep(self.t2 + 4)
        for i, cor in enumerate(self.notsoFreshList):
            if self.exiting:
                sys.exit()
            if self.running:
                self.m.x = cor[0]
                self.m.y = cor[1]
                self.m.mouseAction(self.t1)
                time.sleep(self.t2 + 3)
                if functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.notsoFreshList[0]),
                                    True):
                    time.sleep(self.t2)
                    self.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Copiying Password: (sentence) %s", (self.defaultWallet), None)
                    pc.copy(self.defaultWallet.strip(',()'))
                    time.sleep(self.t2 + 4)
                    self.m.x = self.pasteList[0]
                    self.m.y = self.pasteList[1]
                    self.m.mouseAction(self.t1)
                    time.sleep(self.t2 + 4)
                elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.notsoFreshList[2]),
                                      True):
                    time.sleep(self.t2)
                    for homecor in self.HomeList:
                        self.m.x = homecor[0]
                        self.m.y = homecor[1]
                        time.sleep(self.t2 + 3)
                        self.m.mouseAction(self.t1)
                    if self.pin and self.g.checkPin(self.it1):
                        self.enterPin()
                    time.sleep(self.t2 + 5)
                elif functools.reduce(lambda x, y: x and y, map(lambda p, q: p == q, cor, self.notsoFreshList[3]),
                                      True):
                    self.m.mouseAction(self.t1)
                    time.sleep(self.t2 + 7)
                    return False

    # Convert __del__ function
    cdef public void __del__(self):
        stop = threading.Event()
        stop.set()
        while (not stop.is_set()):
            print("Shutting down !")
        sys.exit(0)