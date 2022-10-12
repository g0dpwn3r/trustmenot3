import mysql.connector

class Database:

    mysql = None
    cursor = None
    host = ""
    user = ""
    password = ""
    database = ""
    count = 0

    def __init__(self, host, user, password, database):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password)
        self.cursor = self.mysql.cursor()
        self.cursor.execute("USE {}".format(self.database))

    def get_data_row(self, id):
        self.cursor.execute("SELECT data FROM zinnen WHERE zinnenID = %s LIMIT 1", (str(id),))
        return self.cursor.fetchone()

    def save_wallet(self, walletName, walletAmount):
        self.cursor.execute("INSERT INTO wallets (walletName, walletAmount) VALUE(%s, %s)", (walletName, walletAmount))
        self.mysql.commit()

    def get_data_count(self):  
        self.cursor.execute("SELECT COUNT(zinnenID) FROM zinnen")
        self.count = self.cursor.fetchone()

    def __del__(self):
        self.cursor.close()
        self.mysql.close()
