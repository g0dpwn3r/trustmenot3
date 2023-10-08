from setuptools import setup


import time
import numpy as np
import argparse
import win32gui

import ctypes
import pyperclip as pc
import functools
import pyautogui
import mouse
import pynput
from pynput.keyboard import Key, Controller
import pynput.keyboard
import mysql.connector

import Mouse
import Core
import Graphics
import Database
import Excel

from setuptools import setup, find_packages
from Cython.Build import cythonize

setup(
    name='Trustmenot3',
    version='0.8',
    packages=find_packages(),
    ext_modules=cythonize(["*.py", "Inc/**/*.py"]),
)