import mysql.connector

class Database:

    mysql = None
    cursor = None
    host = ""
    user = ""
    password = ""
    database = ""
    port = 3306
    count = 0

    def __init__(self, host, user, password, database, port):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.port = port
        self.mysql = mysql.connector.connect(host=self.host, user=self.user, password=self.password, port=self.port)
        self.cursor = self.mysql.cursor()
        self.cursor.execute("USE {}".format(self.database))

    def get_data_row(self, id):
        self.cursor.execute("SELECT data FROM zinnen WHERE zinnenID = %s LIMIT 1", (str(id),))
        return self.cursor.fetchone()

    def get_word_id(self, data):
        data = data.split()
        self.cursor.execute("SELECT woordenID FROM woorden "
                            "WHERE woord1 = %s AND woord2 = %s AND woord3 = %s AND woord4 = %s AND woord5 = %s "
                            "AND woord6 = %s AND woord7 = %s AND woord8 = %s AND woord9 = %s AND woord10 = %s AND woord11 = %s AND woord12 = %s LIMIT 1",
                            (data[0], data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9],
                             data[10], data[11]))
        return self.cursor.fetchone()

    def get_sent_id(self, data):
        self.cursor.execute("SELECT zinnenID FROM zinnen WHERE data = %s LIMIT 1", (data,))
        return self.cursor.fetchone()

    def save_wallet(self, walletName, walletAmount, woordenID, zinnenID):
        self.cursor.execute("INSERT INTO wallets (walletName, walletAmount, woordenID, zinnenID) VALUE(%s, %s, %s, %s)", (walletName, walletAmount, woordenID, zinnenID))
        self.mysql.commit()

    def get_data_count(self):
        self.cursor.execute("SELECT COUNT(zinnenID) FROM zinnen")
        self.count = self.cursor.fetchone()

    def get_wallet_info(self):
        self.cursor.execute("SELECT * FROM wallets")
        return self.cursor.fetchall()

    def __del__(self):
        self.cursor.close()
        self.mysql.close()
