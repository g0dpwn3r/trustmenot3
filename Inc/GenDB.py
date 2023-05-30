import argparse
import collections
import mysql.connector
import time
import logging
from itertools import combinations
import pandas as pd

class GenDB:

    mysql = None
    cursor = None
    host = ""
    user = ""
    password = ""
    database = ""
    excelfile = ""
    zinnen = []
    woorden = []
    tables = {}

    def __init__(self, host, user, password, database, port, excelfile, resume, length24):
        print("hij start %s", self.database)
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.excelfile = excelfile
        self.resume = resume
        self.length24 = length24
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
        self.cursor = self.mysql.cursor(buffered=True)
        if not self.resume:
            self.create_tables()
            self.fetch_woorder(self.excelfile)
            self.create_woorden(self.woorden)
        self.fetch_woorder(self.excelfile)
        self.create_zinnen(self.woorden)

    def create_tables(self):
        self.cursor.execute("DROP DATABASE {};".format(self.database))
        self.cursor.execute("CREATE DATABASE IF NOT EXISTS {};".format(self.database))
        self.cursor.execute("USE {};".format(self.database))
        print("Hij doet het %s", self.database)
        self.tables['woorden'] = ("CREATE TABLE IF NOT EXISTS woorden("
                            "woordenID int AUTO_INCREMENT PRIMARY KEY,"
                            "woord1 varchar(255),"
                            "woord2 varchar(255),"
                            "woord3 varchar(255),"
                            "woord4 varchar(255),"
                            "woord5 varchar(255),"
                            "woord6 varchar(255),"
                            "woord7 varchar(255),"
                            "woord8 varchar(255),"
                            "woord9 varchar(255),"
                            "woord10 varchar(255),"
                            "woord11 varchar(255),"
                            "woord12 varchar(255)"
                            ") ENGINE = MyISAM;"
                            )

        self.tables['l_woorden'] = ("CREATE TABLE IF NOT EXISTS l_woorden("
                                  "l_woordenID int AUTO_INCREMENT PRIMARY KEY,"
                                  "woord1 varchar(255),"
                                  "woord2 varchar(255),"
                                  "woord3 varchar(255),"
                                  "woord4 varchar(255),"
                                  "woord5 varchar(255),"
                                  "woord6 varchar(255),"
                                  "woord7 varchar(255),"
                                  "woord8 varchar(255),"
                                  "woord9 varchar(255),"
                                  "woord10 varchar(255),"
                                  "woord11 varchar(255),"
                                  "woord12 varchar(255),"
                                  "woord13 varchar(255),"
                                  "woord14 varchar(255),"
                                  "woord15 varchar(255),"
                                  "woord16 varchar(255),"
                                  "woord17 varchar(255),"
                                  "woord18 varchar(255),"
                                  "woord19 varchar(255),"
                                  "woord20 varchar(255),"
                                  "woord21 varchar(255),"
                                  "woord22 varchar(255),"
                                  "woord23 varchar(255),"
                                  "woord24 varchar(255)"
                                  ") ENGINE = MyISAM;"
                                  )

        self.tables['zinnen'] = ("CREATE TABLE IF NOT EXISTS zinnen("
                    "zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                    "data text"
                    ") ENGINE = MyISAM;")

        self.tables['l_zinnen'] = ("CREATE TABLE IF NOT EXISTS l_zinnen("
                                 "l_zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                                 "data text"
                                 ") ENGINE = MyISAM;")

        self.tables['wallets'] = ("CREATE TABLE IF NOT EXISTS wallets("
                    "walletID int AUTO_INCREMENT PRIMARY KEY,"
                    "walletName varchar(50),"
                    "walletAmount decimal(4,2),"
                    "woordenID int,"
                    "l_woordenID int,"
                    "zinnenID int,"
                    "l_zinnenID int,"
                    "CONSTRAINT FK_woorden FOREIGN KEY (woordenID)"
                    "REFERENCES woorden(woordenID),"
                    "CONSTRAINT FK_l_woorden FOREIGN KEY (l_woordenID)"
                    "REFERENCES l_woorden(woordenID),"
                    "CONSTRAINT FK_zinnen FOREIGN KEY (zinnenID)"
                    "REFERENCES zinnen(zinnenID),"
                    "CONSTRAINT FK_l_zinnen FOREIGN KEY (l_zinnenID)"
                    "REFERENCES l_zinnen(l_zinnenID)"
                    ") ENGINE = MyISAM;")

        self.tables['log'] = ("CREATE TABLE IF NOT EXISTS log("
                                  "logID int AUTO_INCREMENT PRIMARY KEY,"
                                  "created TIME,"
                                  "name varchar(25),"
                                  "level varchar(15),"
                                  "message varchar(150)"
                                  ") ENGINE = MyISAM;")

        for t in self.tables:
            table_description = self.tables[t]
            self.cursor.execute(table_description)

    def fetch_woorder(self, excelfile):
        woorden = pd.read_excel(excelfile, usecols="Q:AB").values.tolist()
        for w in woorden:
            self.woorden.append(w)

    def convert_wordlist(self, woorden):
        self.woorden = list()
        if self.length24:
            temp = collections.deque(maxlen=24)
            for w in woorden:
                for woord in w:
                    if type(woord) == str:
                        temp.append(woord)
                self.woorden.append(list(temp))
            self.woorden.pop(0)
        else:
            for w in woorden:
                for woord in w:
                    self.woorden.append(woord)

    def create_woorden(self, woorden):
        print("Hij is met de woorden bezig")
        if self.length24:
            self.convert_wordlist(woorden)
            sql = "INSERT INTO l_woorden(woord1, woord2, woord3, woord4, woord5, woord6, woord7, woord8, woord9, woord10, woord11, woord12, woord13, woord14, woord15, woord16, woord17, woord18, woord19, woord20, woord21, woord22, woord23, woord24) " \
                  "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            self.cursor.executemany(sql, self.woorden)
        else:
            sql = "INSERT INTO woorden(woord1, woord2, woord3, woord4, woord5, woord6, woord7, woord8, woord9, woord10, woord11, woord12) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            self.cursor.executemany(sql, self.woorden)
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
                print("Error: %s".format(e))

    def combi(self, combi, sql, check_sql):
        for y in combinations(self.woorden, combi):
            for x in y:
                self.cursor.execute(check_sql, [' '.join(map(str, x))])
                check_val = self.cursor.fetchone()
                if check_val:
                    check_val = str(check_val)
                    check_val = check_val.strip("(',)")
                    val = ' '.join(map(str, x))
                    val = val.strip("'")
                    if check_val != val:
                        self.cursor.execute(sql, [' '.join(map(str, x))])
                else:
                    self.cursor.execute(sql, [' '.join(map(str, x))])

    def create_zinnen(self, woorden):
        print("Hij is de zinnen aan het creeeren")
        self.cursor.execute("USE {}".format(self.database))
        if self.length24:
            sql = "INSERT INTO l_zinnen(data) VALUES(%s)"
            check_sql = "SELECT data FROM l_zinnen WHERE data = %s"
            self.convert_wordlist(woorden)
            self.combi(24, sql, check_sql)
        else:
            sql = "INSERT INTO zinnen(data) VALUES(%s)"
            check_sql = "SELECT data FROM  zinnen WHERE data = %s"
            self.combi(12, sql, check_sql)
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
            print("Error: {0}".format(e))



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-H', '--host', required=True, type=str, help='Host van je MYSQL database')
    parser.add_argument('-u', '--user', required=True, type=str, help='Gebruikersnaam van je MYSQL database')
    parser.add_argument('-P', '--port', required=True, type=str, help='De poort van je MYSQL database ')
    parser.add_argument('-p', '--password', required=True, type=str, help='Wachtwoord van je MYSQL database ')
    parser.add_argument('-db', '--database', required=True, type=str, help='Database van je MYSQL database')
    parser.add_argument('-ef', '--excelfile', required=True, type=str, help="Pad naar je excel bestand")
    parser.add_argument('-r', '--resume', required=False, action='store_true', help='Hervatten van database vullen')
    parser.add_argument('-24', '--length24', required=False, action='store_true', help='Database vullen met 24 woorden in plaats van 12')
    args = parser.parse_args()
    GenDB(args.host, args.user, args.password, args.database, args.port, args.excelfile, args.resume, args.length24)


