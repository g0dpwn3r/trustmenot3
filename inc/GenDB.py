import time

import mysql.connector
import random
import argparse
import logging
import os
from inspect import currentframe, getframeinfo

import pandas as pd

import Database
import Core

from itertools import combinations

class GenDB():
    mysql = None
    cursor = None
    log = None
    frameinfo = None
    db = None
    resume = True
    verbose = False
    destroy = False
    length24 = False
    host = ""
    user = ""
    password = ""
    database = ""
    excelfile = ""
    col = ""
    starttime = 0
    endtime = 0
    zinnen = []
    woorden = []
    tables = {}

    def __init__(self, host, user, password, database, port, excelfile, col, resume, length24, destroy):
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

        self.startime = time.time()
        if not self.resume:
            if self.destroy:
                self.delete_db()
            self.create_log_table()
            self.create_tables()
            self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "hij start met regenereeren", None, None)

            self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Hij begint opnieuw (self.resume) %r", [self.resume], None)

            self.fetch_woorder(self.excelfile)
            self.create_woorden()

        self.fetch_woorder(self.excelfile)
        self.endtime = time.time() - self.startime
        self.log.save("Regenerator:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                    "De tijd is ongeveer %2.f seconden lang", (self.endtime,), None)
        self.create_zinnen()

    def delete_db(self):
        self.cursor.execute("DROP DATABASE {}".format(self.database))
        print("darabase deleted")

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
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Database %s wordt gebruikt", self.database, None)

        self.tables['woorden'] = ("CREATE TABLE IF NOT EXISTS woorden("
                            "woordenID int AUTO_INCREMENT PRIMARY KEY,"
                            "data varchar(500)"
                            ") ENGINE = MyISAM;"
                            )

        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Tabel woorden aangemaakt met deze syntax (%s)", self.tables['woorden'], None)


        self.tables['zinnen'] = ("CREATE TABLE IF NOT EXISTS zinnen("
                    "zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                    "data text"
                    ") ENGINE = MyISAM;")
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Tabel zinnen aangemaakt met deze syntax (%s)", self.tables['zinnen'], None)

        self.tables['l_zinnen'] = ("CREATE TABLE IF NOT EXISTS l_zinnen("
                                 "l_zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                                 "data text"
                                 ") ENGINE = MyISAM;")
        self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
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
                self.zinnen.append(woord)

    def create_woorden(self):
        random.shuffle(self.woorden)
        sql = "INSERT INTO woorden(data) VALUES(%s)"
        self.cursor.executemany(sql, self.woorden)
        try:
            self.mysql.commit()
            self.log.save("Regenerator:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Tabel woorden of worden gecommit", None, None)
        except self.mysql.errors.InternalError as e:
            self.log.save("Regenerator:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Mysql error (%s)", e, self.mysql.errors.InternalError)

    def combi(self, combi, sql, check_sql):
        for y in combinations(self.zinnen, combi):
            random.shuffle(y)
            val = ' '.join(map(str, y))
            self.cursor.execute(check_sql, (val,))
            check_val = self.cursor.fetchone()
            if check_val[0] == 0:
                self.cursor.execute(sql, (val, ))

    def create_zinnen(self):
        random.shuffle(self.zinnen)
        self.log.save("Regenerator:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                    "Creeert zinnen", None, None)
        self.cursor.execute("USE {}".format(self.database))
        if self.length24:
            sql = "INSERT INTO l_zinnen(data) VALUES(%s)"
            check_sql = "SELECT COUNT(l_zinnenID) FROM l_zinnen WHERE data = %s"
            self.combi(24, sql, check_sql)

        else:
            sql = "INSERT INTO zinnen(data) VALUES(%s)"
            check_sql = "SELECT COUNT(zinnenID) FROM zinnen WHERE data = %s"
            self.combi(12, sql, check_sql)

        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
            self.log.save("Regenerator:", logging.INFO, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Mysql error: %s",
                         e, self.mysql.errors.InternalError)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-H', '--host', required=True, type=str, help='Host van je MYSQL database')
    parser.add_argument('-u', '--user', required=True, type=str, help='Gebruikersnaam van je MYSQL database')
    parser.add_argument('-P', '--port', required=True, type=str, help='De poort van je MYSQL database ')
    parser.add_argument('-p', '--password', required=True, type=str, help='Wachtwoord van je MYSQL database ')
    parser.add_argument('-db', '--database', required=True, type=str, help='Database van je MYSQL database')
    parser.add_argument('-ef', '--excelfile', required=True, type=str, help="Pad naar je excel bestand")
    parser.add_argument('-ec', '--excol', required=True, type=str, help="Excel colum to read!")
    parser.add_argument('-r', '--resume', required=False, action='store_true', help='Hervatten van database vullen')
    parser.add_argument('-24', '--length24', required=False, action='store_true', help='Database vullen met 24 woorden in plaats van 12')
    parser.add_argument('-v', '--verbose', required=False, action="store_true", help="Verbose output")
    parser.add_argument('-D', '--destroy', required=False, action="store_true", help="Delete Database !")

    args = parser.parse_args()
    GenDB.db = Database.Database(args.host, args.user, args.password, args.database, args.port)
    GenDB(args.host, args.user, args.password, args.database, args.port, args.excelfile, args.excol, args.resume, args.length24, args.destroy)


