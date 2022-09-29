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
from pynput.keyboard import Key, Controller
import pynput
import mysql.connector

from Inc import Mouse
from Inc import Bot
from Inc import Graphics
from Inc import Database
from Inc import Excel


setup(console=['main.py'])