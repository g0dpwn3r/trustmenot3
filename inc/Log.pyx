# custom_logger.pyx
# cython: language_level=3

import logging
import sys
import time
from inspect import currentframe, getframeinfo
import os
import Core

cdef class CustomLogger(logging.Logger):
    cdef Core.Core db
    cdef int flushamount
    cdef bint verbose

    def __cinit__(self):
        self.db = Core.Core.db
        self.verbose = Core.Core.verbose
        self.flushamount = Core.Core.flushamount

    cpdef void save(self, str message, int log_level=logging.INFO, str filename=None, int lineno=None, *args, **kwargs):
        cdef logging.LogRecord record
        record = self.makeRecord(self.name, log_level, filename, lineno, message, args, kwargs)
        if self.verbose:
            self.info(record.getMessage())
        self.handle(record)

    cpdef bint handle(self, logging.LogRecord record) except -1:
        cdef list loglist
        cdef tuple log_entry
        try:
            assert isinstance(record, logging.LogRecord)
            self.format(record)
            self.log(record.level, record.getMessage())
            log_entry = (
                time.strftime('%Y-%m-%d %H:%M:%S'), record.created, record.relativeCreated, record.threadName, record.thread,
                record.msecs, record.name, record.levelname,
                os.path.abspath(record.pathname), record.filename, record.module, record.funcName, record.processName,
                record.process, record.lineno, record.getMessage()
            )
            loglist = [log_entry]
            self.db.save_log(loglist)
            return True
        except Exception as e:
            self.error("Error: %s", str(e))
            return False
