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
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, database=self.database)
        self.cursor = self.mysql.cursor()

    def get_data_row(self, id):
        self.cursor.execute("SELECT data FROM zinnen WHERE id = %s LIMIT 1", (str(id),))
        return self.cursor.fetchone()

    def save_wallet(self, walletName):
        self.cursor.execute("INSERT INTO wallets (wallet) VALUE(%s)", (walletName,))
        self.mysql.commit()

    def get_data_count(self):  
        self.cursor.execute("SELECT COUNT(id) FROM zinnen")
        self.count = self.cursor.fetchone()

    def __del__(self):
        self.cursor.close()
        self.mysql.close()
