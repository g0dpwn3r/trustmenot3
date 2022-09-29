import mysql.connector
from itertools import combinations
import argparse



def main():
        parser = argparse.ArgumentParser(description="Combinaties maken")
        parser.add_argument('-H', '--host', required=True, type=str, help='Mysql database host')
        parser.add_argument('-u', '--user', required=True, type=str, help="Mysql database user")
        parser.add_argument('-p', '--password', required=True, type=str, help='Mysql database password')
        parser.add_argument('-db', '--database', required=True, type=str, help="Mysql database name")
        parser.add_argument('-r', '--resume', required=False, type=str, help="Resume file")
        mysql = mysql.connector.connect(
            host=parser.host,
            user=parser.user,
            password=parser.password,
            database=parser.database
        )
        cur = mysql.cursor(buffered=True)
        if not parser.resume:
            cur.execute("CREATE TABLE woorden ("
                        "WoordID int,"
                        "woord1 varchar(50),"
                        "woord2 varchar(50),"
                        "woord3 varchar(50),"
                        "woord4 varchar(50),"
                        "woord5 varchar(50),"
                        "woord6 varchar(50),"
                        "woord7 varchar(50),"
                        "woord8 varchar(50),"
                        "woord9 varchar(50),"
                        "woord10 varchar(50),"
                        "woord11 varchar(50),"
                        "woord12 varchar(50),"
                        )

            cur.execute("CREATE TABLE zinnen("
                        "zinnenID int, "
                        "zin text")

            cur.execute("CREATE TABLE wallets("
                        "walletID int, "
                        "walletName varchar(50)"
                        "walletAmount bigint,"
                        "woordenID int,"
                        "zinnenID int")

        cur.execute("SELECT * FROM woorden")
        x = ""
        res = cur.fetchall()
        sql = "INSERT INTO zinnen(data) VALUES(%s)"
        check_sql = "SELECT data FROM zinnen WHERE data = %s LIMIT 1"



        for i in combinations(res, 12):
            for x in i:
                cur.execute(check_sql, (' '.join(x),))
                check_val = cur.fetchone()
                if ' '.join(check_val,) !=  ' '.join(x,):
                    cur.execute(sql, (' '.join(x),))
            try:
                mysql.commit()
            except mysql.errors.InternalError:
                print("error")


if __name__ == '__main__':
    main()


