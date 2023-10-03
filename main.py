#!/bin/python

import argparse
import logging

from pynput import keyboard
from pynput.keyboard import Key

from inspect import currentframe, getframeinfo

import os
import Core
import Log

log = None

def on_press(key):
    global log
    log = Log.Log()

    if key == Key.space:
        log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Hij neemt even  pauze (running) %r",
                 [Core.Core.running], None)
        Core.Core.running = not Core.Core.running
    elif key == Key.esc:
        print(log)
        log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                    "Hij stop ermee (exiting)",
                 [Core.Core.exiting], None)
        Core.Core.exiting = True
        return False

def main():

    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-H', '--host', required=False, type=str, help='Host van je MYSQL database')
    parser.add_argument('-u', '--user', required=False, type=str, help='Gebruikersnaam van je MYSQL database')
    parser.add_argument('-p', '--password', required=False, type=str, help='Wachtwoord van je MYSQL database')
    parser.add_argument('-P', '--port', required=False, type=int, help='mysql port')
    parser.add_argument('-db', '--database', required=False, type=str, help='Database van je MYSQL database')
    parser.add_argument('-dt', '--datatype', required=True, type=str, help='Het data type E.G. excel mysql')
    parser.add_argument('-ec', '--excelcol', required=False, type=str,
                        help='De collom waaruit de zinnen gepakt moeten worden')
    parser.add_argument('-sf', '--savefile', required=True, type=str, help='Het pad van je save bestand')
    parser.add_argument('-ef', '--excelfile', required=False, type=str, help="Pad naar je excel bestand")
    parser.add_argument('-wf', '--walletfile', required=False, type=str,
                        help='Pad naar het bestand wat de wallets die vol zijn bijhoud')
    parser.add_argument('-t1', '--timer1', required=True, type=float,
                        help='De tijd dat het programma moet wachten bij het clicken van een nieuwe wallet')
    parser.add_argument('-t2', '--timer2', required=True, type=float,
                        help='De tijd voor nieuwe vensters te openen')
    parser.add_argument('-r', '--resume', required=False, type=str, help="Het bestand waarvan je wilt hervatten")
    parser.add_argument('-v', '--verbose', required=False, help="Prints output in terminal window", action='store_true')
    parser.add_argument('-rn', '--resumenumber', required=False, type=int, help="Het nummer waarvan je wilt beginnen")
    parser.add_argument('-l', '--limit', required=False, type=int, help="Hoeveel zinnen moet hij verwerken")
    parser.add_argument('-pin', '--pin', required=True, type=str, help="De pincode van je wallet")
    parser.add_argument('-it1', '--thres1', required=True, type=int,
                        help="Het verschil tussen plaatjes")
    parser.add_argument('-it2', '--thres2', required=True, type=int, help="Het verschil tussen plaatjes maar dan hoger")

    parser.add_argument('-bst', '--bthres', required=True, type=int, help="Threshold 2")
    parser.add_argument('-cf', '--configfile', required=True, type=str,
                        help="Het pad naar de cordinaten bestand gemaakt met setup_wizard.py")
    parser.add_argument('-wT', '--window_title', required=True, type=str,
                        help="De titel van het venster van emulator")
    parser.add_argument('-F', '--firstime', required=False, action='store_true',
                        help="Voegt de nieuwe cooordinaten toe via de setup wizzard")
    parser.add_argument('-Np', '--newphone', required=False, action='store_true',
                        help="Creeert een nieuwe database dit kan heel lang duren")
    parser.add_argument('-Ndb', '--newdatabase', required=False, action='store_true', help="For Destroying database and drop all tables")
    parser.add_argument('-S', '--secure', required=False, action='store_true',
                        help="Als hij niet kan plakken gebruik deze optie")
    parser.add_argument('-gDB', '--genDB', required=False, action='store_true',
                        help="Genereer meer wachtwoorden van excelfile -ef is hierbij verplich als je de -Np optie gebruikt maakt hij een nieuwe database aan ")
    parser.add_argument('-D', '--direct', required=False, action='store_true',
                        help="Begin meteen met wachtwoorden cracken !")
    parser.add_argument('-C', '--countdown', required=False, type=int,
                        help="Begin programma met aftellen")
    parser.add_argument('-lF', '--flush', required=True, type=int, help="Hoe vaak moet de log informatie opgeslagen worden")
    parser.add_argument('-24', '--length24', required=False, action='store_true',
                        help='24 woorden in plaats van 12')

    args = parser.parse_args()

    with keyboard.Listener(on_press=on_press) as k:
        Core.Core(args)
        k.join()



if __name__ == '__main__':
    main()










