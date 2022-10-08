import itertools
import json

import mysql.connector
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

    def __init__(self, host, user, password, database, excelfile, resume):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.excelfile = excelfile
        self.fetch_woorder(excelfile)
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, database=self.database)
        self.cursor = self.mysql.cursor(buffered=True)
        if resume:
            self.resume = resume
            self.create_zinnen(self.woorden)
        else:
            self.create_tables()
            self.create_woorden(self.woorden)
            self.create_zinnen(self.woorden)

    def create_tables(self):
        self.cursor.execute("DROP DATABASE trustmenot3")
        self.cursor.execute("CREATE DATABASE trustmenot3")
        self.cursor.execute("USE trustmenot3")
        self.cursor.execute("CREATE TABLE woorden("
                            "woordID int AUTO_INCREMENT PRIMARY KEY,"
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
                            ");"
                            )

        self.cursor.execute("CREATE TABLE zinnen("
                    "zinnenID int AUTO_INCREMENT PRIMARY KEY, "
                    "data text"
                    ");")

        self.cursor.execute("CREATE TABLE wallets("
                    "walletID int AUTO_INCREMENT PRIMARY KEY, "
                    "walletName varchar(50),"
                    "walletAmount decimal(4,2),"
                    "woordenID int,"
                    "zinnenID int"
                    ");")

    def fetch_woorder(self, excelfile):
        woorden = pd.read_excel(excelfile, usecols="Q:AB").values.tolist()
        for w in woorden:
            self.woorden.append([str(r) for r in w])
            print(type(w))
        print(type(self.woorden))

    def create_woorden(self, woorden):
        sql = "INSERT INTO woorden(woord1, woord2, woord3, woord4, woord5, woord6, woord7, woord8, woord9, woord10, woord11, woord12) VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
        self.cursor.executemany(sql, woorden)
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
                print("Error: %s".format(e))


    def create_zinnen(self, woorden):
        sql = "INSERT INTO zinnen(data) VALUES(%s)"
        check_sql = "SELECT data FROM zinnen WHERE data = %s LIMIT 1"
        for i in combinations(woorden, 12):
            for x in i:
                print(x)
                self.cursor.execute(check_sql, (' '.join(x),))
                check_val = str(self.cursor.fetchone())
                if check_val:
                    if ' '.join(check_val,) != ' '.join(x,):
                        self.cursor.execute(sql, (' '.join(x),))
                    else:
                        print("Hallo hij heeft 2 keer de zelfde {0}".format(check_val))
                else:
                    print("Hij heeft niks gevonden {0}".format(check_val))
            try:
                self.mysql.commit()
            except self.mysql.errors.InternalError as e:
                print("Error: {0}".format(e))

    def __del__(self):
        self.cursor.close()
        self.mysql.close()


if __name__ == '__main__':
    GenDB('10.0.5.100', 'root', '5NWYaOyPcbhx3x4gPNp3', 'trustmenot3', '../2.xls', True)

