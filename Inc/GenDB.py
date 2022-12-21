import argparse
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

    def __init__(self, host, user, password, database, port, excelfile, resume):
        print("hij start %s", self.database)
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.excelfile = excelfile
        self.resume = resume
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
        self.cursor = self.mysql.cursor(buffered=True)
        if not self.resume:
            self.create_tables()
            self.fetch_woorder(self.excelfile)
            self.create_woorden(self.woorden)
        self.fetch_woorder(self.excelfile)
        self.create_zinnen(self.woorden)

    def create_tables(self):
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

        self.tables['zinnen'] = ("CREATE TABLE IF NOT EXISTS zinnen("
                    "zinnenID int AUTO_INCREMENT PRIMARY KEY,"
                    "data text"
                    ") ENGINE = MyISAM;")

        self.tables['l_zinnen'] = ("CREATE TABLE IF NOT EXISTS l_zinnen("
                                 "lzinnenID int AUTO_INCREMENT PRIMARY KEY,"
                                 "data text"
                                 ") ENGINE = MyISAM;")

        self.tables['wallets'] = ("CREATE TABLE IF NOT EXISTS wallets("
                    "walletID int AUTO_INCREMENT PRIMARY KEY,"
                    "walletName varchar(50),"
                    "walletAmount decimal(4,2),"
                    "woordenID int,"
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
        woorden = pd.read_excel(excelfile, usecols="Q:AB").values.tolist()
        for w in woorden:
            self.woorden.append(w)

    def convert_wordlist(self, woorden):
        self.woorden = list()
        for w in woorden:
            for woord in w:
                self.woorden.append(woord)

    def create_woorden(self, woorden):
        print("Hij is met de woorden bezig")
        sql = "INSERT INTO woorden(woord1, woord2, woord3, woord4, woord5, woord6, woord7, woord8, woord9, woord10, woord11, woord12) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        self.cursor.executemany(sql, self.woorden)
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
                print("Error: %s".format(e))


    def create_zinnen(self, woorden):
        print("Hij is de zinnen aan het creeeren")
        self.cursor.execute("USE {}".format(self.database))
        sql = "INSERT INTO zinnen(data) VALUES(%s)"
        check_sql = "SELECT data FROM zinnen WHERE data = %s LIMIT 1"
        self.convert_wordlist(woorden)
        for x in combinations(self.woorden, 12):
            self.cursor.execute(check_sql, [' '.join(map(str, x))])
            check_val = self.cursor.fetchone()
            if check_val:
                check_val = str(check_val)
                check_val = check_val.strip("(',)")
                if check_val == ' '.join(map(str, x)):
                    self.cursor.execute(sql, [' '.join(map(str, x))])
            else:
                self.cursor.execute(sql, [' '.join(map(str, x))])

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
    args = parser.parse_args()
    GenDB(args.host, args.user, args.password, args.database, args.port, args.excelfile, args.resume)


