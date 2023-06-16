from distutils.core import setup
import py2exe


import time
import numpy as np
import argparse

import ctypes
import pyperclip as pc
import functools
import pyautogui
import mouse
import pynput
from pynput.keyboard import Key, Controller
import pynput.keyboard
import mysql.connector

from Inc import Mouse
from Inc import Core
from Inc import Graphics
from Inc import Database
from Inc import Excel

options={"py2exe": {'includes': ["Inc.Mouse",
                                 "Inc.Bot", "Inc.Graphics", "Inc.Database", "Inc.Excel"
                                 "argparse", "mysql.connector", "pyautogui", "functools"
                                 "pyperclip", "mouse", "pynput", "pynput.keyboard"]}}

setup(console=['main.py'])