# thread_logger.pyx
# cython: language_level=3

import logging
import logging.config
from threading import Thread

import Core
import Log

cdef class ThreadLogger:
    cdef Log.Log log
    cdef logging.Logger logger
    cdef str name

    def __init__(self, str name):
        self.log = Log.Log()
        self.name = name

    def filter(self, logging.LogRecord record) -> bint:
        return record.threadName == self.name

    def start(self, str thread_name):
        self.log.setLevel(logging.ERROR)
        self.log.setFormatter(Log.Log.formatter)
        self.log.addFilter(self)
        self.logger = logging.getLogger()
        self.logger.addHandler(self.log)
        return self.log

    def stop(self):
        logging.getLogger().removeHandler(self.log)
        self.log.close()