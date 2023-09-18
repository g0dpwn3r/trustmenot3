# mouse.pyx
# cython: language_level=3

import logging
import mouse
from inspect import currentframe, getframeinfo
import os
import Core

cdef class Mouse:
    cdef object m
    cdef object log
    cdef int x
    cdef int y

    def __cinit__(self):
        self.log = Core.Core.log

    def mouseAction(self, int t1):
        mouse.move(self.x, self.y, t1)
        self.log.save("Mouse:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Mouse coordinates are; (X: %d), (Y: %d)", (self.x, self.y), None, None)
        mouse.click('left')
