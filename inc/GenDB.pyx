# gendb.pyx
# cython: language_level=3

import time
import random
import argparse
import logging
import os
import pandas as pd
import Database
import Core
from itertools import combinations
import mysql.connector

cdef class GenDB:
    cdef mysql.connector.MySQLConnection mysql
    cdef mysql.connector.cursor cursor
    cdef Core.Core log
    cdef getframeinfo frameinfo
    cdef Database.Database db
    cdef bint resume
    cdef bint verbose
    cdef bint destroy
    cdef bint length24
    cdef str host
    cdef str user
    cdef str password
    cdef str database
    cdef int port
    cdef str excelfile
    cdef str col
    cdef int starttime
    cdef int endtime
    cdef list zinnen
    cdef list woorden
    cdef dict tables

    def __init__(self, str host, str user, str password, str database, int port, str excelfile, str col, bint resume, bint length24, bint destroy):
        self.log = Core.Core.log
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.excelfile = excelfile
        self.col = col
        self.verbose = Core.Core.verbose
        self.resume = resume
        self.length24 = length24
        self.destroy = destroy
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
        self.cursor = self.mysql.cursor(buffered=True)

        self.starttime = int(time.time())
        if not self.resume:
            if self.destroy:
                self.delete_db()
            self.create_log_table()
            self.create_tables()
            self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                          "hij start met regenereeren", None, None)

            self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                          "Hij begint opnieuw (self.resume) %r", [self.resume], None)

            self.fetch_woorder(self.excelfile)
            self.create_woorden()

        self.fetch_woorder(self.excelfile)
        self.endtime = int(time.time()) - self.starttime
        self.log.save("Regenerator:", logging.CRITICAL, os.path.basename(__file__), self.getframeinfo().lineno,
                      "De tijd is ongeveer %2.f seconden lang", (self.endtime,), None)
        self.create_zinnen()

    def delete_db(self):
        self.cursor.execute("DROP DATABASE {}".format(self.database))
        print("database deleted")

    def create_log_table(self):
        self.cursor.execute("CREATE DATABASE IF NOT EXISTS {}".format(self.database))
        self.cursor.execute("USE {};".format(self.database))
        self.tables['log'] = ("CREATE TABLE IF NOT EXISTS log("
                              "logID int AUTO_INCREMENT PRIMARY KEY,"
                              "asctime datetime,"
                              "created varchar(50),"
                              "relativecreated varchar(50),"
                              "threadname varchar(150),"
                              "thread varchar(500),"
                              "msecs varchar(50),"
                              "name varchar(25),"
                              "level varchar(25),"
                              "pathname varchar(200),"
                              "filename varchar(50),"
                              "module varchar(50),"
                              "funcname varchar(50),"
                              "processname varchar(100),"
                              "process varchar(250),"
                              "lineno varchar(200),"
                              "message varchar(1000)"
                              ") ENGINE = MyISAM;")
        table_description = self.tables['log']
        self.cursor.execute(table_description)

    def create_tables(self):
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                      "Database %s wordt gebruikt", self.database, None)

        self.tables['woorden'] = ("CREATE TABLE IF NOT EXISTS woorden("
                                  "woordenID int AUTO_INCREMENT PRIMARY KEY,"
                                  "data varchar(500)"
                                  ") ENGINE = MyISAM;"
                                  )

        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                      "Tabel woorden aangemaakt met deze syntax (%s)", self.tables['woorden'], None)

        self.tables['zinnen'] = ("CREATE TABLE IF NOT EXISTS zinnen("
                                 "zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                                 "data text"
                                 ") ENGINE = MyISAM;")
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                      "Tabel zinnen aangemaakt met deze syntax (%s)", self.tables['zinnen'], None)

        self.tables['l_zinnen'] = ("CREATE TABLE IF NOT EXISTS l_zinnen("
                                   "l_zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                                   "data text"
                                   ") ENGINE = MyISAM;")
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), self.getframeinfo().lineno,
                      "Tabel l_zinnen aangemaakt met deze syntax (%s)", self.tables['l_zinnen'], None)

        self.tables['wallets'] = ("CREATE TABLE IF NOT EXISTS wallets("
                                  "walletID int AUTO_INCREMENT PRIMARY KEY,"
                                  "walletName varchar(50),"
                                  "walletAmount decimal(4,2),"
                                  "woordenID  int,"
                                  "zinnenID int,"
                                  "l_zinnenID int,"
                                  "CONSTRAINT FK_woorden FOREIGN KEY (woordenID)"
                                  "REFERENCES woorden(woordenID),"
                                  "CONSTRAINT FK_zinnen FOREIGN KEY (zinnenID)"
                                  "REFERENCES zinnen(zinnenID),"
                                  "CONSTRAINT FK_l_zinnen FOREIGN KEY (l_zinnenID)"
                                  "REFERENCES l_zinnen(l_zinnenID)"
                                  ") ENGINE = MyISAM;")
        for t in self.tables:
            table_description = self.tables[t]
            self.cursor.execute(table_description)

    def fetch_woorder(self, excelfile):
        woorden = pd.read_excel(excelfile, usecols=self.col).values.tolist()
        for w in woorden:
            for woord in w:
                self.woorden.append((woord,))
                self.zinnen