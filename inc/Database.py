import mysql.connector
from mysql.connector import Error
import logging
import os
from inspect import currentframe, getframeinfo

class Database:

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

    def __init__(self, host, user, password, database, port, verbose):
        self.log = logging.getLogger(__name__)
        self.host = host
        self.verbose = verbose
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        try:

            print(type(self.password))
            self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
            self.cursor = self.mysql.cursor()
            self.cursor.execute("USE {};".format(self.database))
        except Error as e:
            print(f"[DB INIT ERROR] MySQL Error: {e}")
            raise
        except Exception as e:
            print(f"[DB INIT ERROR] General Error: {e}")
            raise



    def get_data_row(self, id):
        self.cursor.execute("SELECT data FROM zinnen WHERE zinnenID = %s ORDER BY RAND() LIMIT 1", (str(id),))
        self.result = self.cursor.fetchone()
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select data from zinnen (zinnenID) %d de waarde (data) %s", (id, self.result),
                                   None)
        return self.result

    def get_data_row_24(self, id):
        self.cursor.execute("SELECT data FROM l_zinnen WHERE l_zinnenID = %s LIMIT 1", (str(id),))
        self.result = int(self.cursor.fetchone()[0])
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select data from langee zinnen (L_zinnenID) %d de waarde (data) %s", (id, self.result),
                                   None)
        return self.result

    def get_word_id(self, data):
        data = data.split()
        for d in data:
            self.cursor.execute("SELECT woordenID FROM woorden WHERE data = %s LIMIT 1", (d,))
            self.result = int(self.cursor.fetchone()[0])
            self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                         "Select data from woorden (woordenID) %s en (data) %s", (self.result, d),
                                       None)
        return self.result

    def get_sent_id(self, data):
        self.cursor.execute("SELECT zinnenID FROM zinnen WHERE data = %s LIMIT 1", (data,))
        self.result = int(self.cursor.fetchone()[0])
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from zinnen (zinnenID) %s, (data) %s", (self.result, data),
                                   None)
        return self.result

    def get_sent_id_24(self, data):
        self.cursor.execute("SELECT l_zinnenID FROM l_zinnen WHERE data = %s LIMIT 1", (data,))
        self.result = int(self.cursor.fetchone()[0])
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from l_zinnen (zinnenID) %d, (data) %s", (self.result, data), None)
        return self.result

    def save_wallet(self, walletName, walletAmount, zinnenID):
        self.cursor.execute("INSERT INTO wallets (walletName, walletAmount, zinnenID) VALUE(%s, %s, %s)",
                            (walletName, walletAmount, zinnenID))
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Insert into wallet (walletName) %s, (walletAmount) %s, (zinnenID) %s",
                                   (walletName, walletAmount, zinnenID), None)
        self.mysql.commit()

    def get_data_count(self):
        self.cursor.execute("SELECT COUNT(zinnenID) FROM zinnen")
        self.count = self.cursor.fetchone()

    def get_wallet_info(self):
        self.cursor.execute("SELECT * FROM wallets")
        self.result = self.cursor.fetchall()
        self.log.save("Database:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Select from wallets (wallet) %s", self.result, None)
        return self.result

    def save_log(self, loglist):
        self.cursor.executemany(
            "INSERT INTO log (asctime, created, relativecreated, threadname, thread, msecs, name, level, pathname, filename, module, funcname, processname, process, lineno, message) VALUE(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            loglist)
        try:
            self.mysql.commit()
        except self.mysql.errors.InternalError as e:
            self.log.save("Regenerator:", logging.ERROR, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                        "Mysql error (%s)", e, self.mysql.errors.InternalError)
    def __del__(self):
        self.cursor.close()
        self.mysql.close()

