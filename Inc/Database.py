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

    def get_data_row_24(self, id):
        self.cursor.execute("SELECT data FROM l_zinnen WHERE l_zinnenID = %s LIMIT 1", (str(id),))
        return self.cursor.fetchone()

    def get_word_id(self, data):
        data = data.split()
        self.cursor.execute("SELECT woordenID FROM woorden "
                            "WHERE woord1 = %s AND woord2 = %s AND woord3 = %s AND woord4 = %s AND woord5 = %s "
                            "AND woord6 = %s AND woord7 = %s AND woord8 = %s AND woord9 = %s AND woord10 = %s AND woord11 = %s AND woord12 = %s LIMIT 1",
                            (data[0], data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9],
                             data[10], data[11]))
        print(self.cursor.fetchone())
        return self.cursor.fetchone()

    def get_word_id_24(self, data):
        data = data.split()
        self.cursor.execute("SELECT woordenID FROM woorden "
                            "WHERE woord1 = %s AND woord2 = %s AND woord3 = %s AND woord4 = %s AND woord5 = %s "
                            "AND woord6 = %s AND woord7 = %s AND woord8 = %s AND woord9 = %s AND woord10 = %s AND woord11 = %s AND woord12 = %s, woord13 = %s AND woord14 = %s AND woord15 = %s AND woord16 = %s AND woord17 = %s "
                            "AND woord18 = %s AND woord19 = %s AND woord20 = %s AND woord21 = %s AND woord22 = %s AND woord23 = %s AND woord24 = %s LIMIT 1",
                            (data[0], data[1], data[2], data[3], data[4], data[5], data[6], data[7], data[8], data[9],
                             data[10], data[11], data[12], data[13], data[14], data[15], data[16], data[17], data[18], data[19], data[20], data[21],
                             data[22], data[23]))
        return self.cursor.fetchone()

    def get_sent_id(self, data):
        self.cursor.execute("SELECT zinnenID FROM zinnen WHERE data = %s LIMIT 1", (data,))
        print(data)
        return self.cursor.fetchone()

    def get_sent_id_24(self, data):
        self.cursor.execute("SELECT l_zinnenID FROM l_zinnen WHERE data = %s LIMIT 1", (data,))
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

    def save_log(self, time, name, level, message):
        self.cursor.execute("INSERT INTO log (created, name, level, message) VALUE(%s, %s, %s, %s)", (time, name, level, message))
        self.mysql.commit()

    def __del__(self):
        self.cursor.close()
        self.mysql.close()
