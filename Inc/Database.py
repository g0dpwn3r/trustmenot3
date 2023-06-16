import time

import mysql.connector
import logging
import os
from inspect import currentframe, getframeinfo

import Log

class Database(Log.Log):

    mysql = None
    cursor = None
    log = None
    host = ""
    user = ""
    password = ""
    database = ""
    port = 3306
    count = 0
    result = []

    def __init__(self, host, user, password, database, port):
        super().__init__()
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
        self.cursor = self.mysql.cursor()
        self.cursor.execute("USE {};".format(self.database))


    def get_data_row(self, id):
        self.cursor.execute("SELECT data"
                                "FROM zinnen AS r1 JOIN"
                                "(SELECT CEIL(RAND() *"
                                "(SELECT MAX(zinnenID)"
                                "FROM random)) AS id)"
                                "AS r2"
                                "WHERE r1.id >= r2.id"
                                "ORDER BY r1.id ASC"
                                    "LIMIT 1", (str(id),))
        self.result = self.cursor.fetchone()
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select data from zinnen (zinnenID) %d de waarde (data) %s", (id, self.result),
                                   None)
        return self.result

    def get_data_row_24(self, id):
        self.cursor.execute("SELECT data FROM l_zinnen WHERE l_zinnenID = %s LIMIT 1", (str(id),))
        self.result = int(self.cursor.fetchone()[0])
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select data from langee zinnen (L_zinnenID) %d de waarde (data) %s", (id, self.result),
                                   None)
        return self.result

    def get_word_id(self, data):
        data = data.split()
        print(data)
        self.cursor.execute("SELECT woordenID FROM woorden "
                            "WHERE data = %s LIMIT 1", (data))
        self.result = int(self.cursor.fetchone()[0])
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select data from woorden (woordenID) %s en (data) %s", (self.result, data),
                                   None)
        return self.result

    def get_sent_id(self, data):
        self.cursor.execute("SELECT zinnenID FROM zinnen WHERE data = %s LIMIT 1", (data,))
        self.result = int(self.cursor.fetchone()[0])
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from zinnen (zinnenID) %s, (data) %s", (self.result, data),
                                   None)
        return self.result

    def get_sent_id_24(self, data):
        self.cursor.execute("SELECT l_zinnenID FROM l_zinnen WHERE data = %s LIMIT 1", (data,))
        self.result = int(self.cursor.fetchone()[0])
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from l_zinnen (zinnenID) %d, (data) %s", (self.result, data), None)
        return self.result

    def save_wallet(self, walletName, walletAmount, woordenID, zinnenID):
        self.cursor.execute("INSERT INTO wallets (walletName, walletAmount, woordenID, zinnenID) VALUE(%s, %s, %s, %s)",
                            (walletName, walletAmount, woordenID, zinnenID))
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Insert into wallet (walletName) %s, (walletAmount) %s, (woordenID) %s, (zinnenID) %s",
                                   (walletName, walletAmount, woordenID, zinnenID), None)
        self.mysql.commit()

    def get_data_count(self):
        self.cursor.execute("SELECT COUNT(zinnenID) FROM zinnen")
        self.count = self.cursor.fetchone()
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select count from zinnen (zinnenID) %d", self.count, None)


    def get_wallet_info(self):
        self.cursor.execute("SELECT * FROM wallets")
        self.result = self.cursor.fetchall()
        self.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from wallets (wallet) %s", self.result, None)
        return self.result

    def save_log(self, loglist):
        self.cursor.executemany(
            "INSERT INTO log (asctime, created, relativecreated, threadname, thread, msecs, name, level, pathname, filename, lineno, message) VALUE(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            loglist[0])
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
            self.save("Regenerator:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                        "Mysql error (%s)", e, self.mysql.errors.InternalError)
    def __del__(self):
        self.cursor.close()
        self.mysql.close()

