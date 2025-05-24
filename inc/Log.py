import logging
import sys
import time
from inspect import currentframe, getframeinfo
import os

from inc. Database import Database


class Log(logging.StreamHandler):

    logger = None
    log = None
    factory = None
    record = None
    db = None
    verbose = None
    formatter = None
    filepath = ""
    lineno = 0
    flushamount = 5
    loglist = []

    def __init__(self, db, verbose = False, flushamount=5):
        super().__init__(stream=sys.stderr)
        self.db = db
        self.verbose = verbose
        self.flushamount = flushamount
        self.logger = logging.getLogger(__name__)
        logging.basicConfig(filename="debug.log", level=logging.INFO)
        if self.verbose:
            self.logger.setLevel(logging.INFO)
        else:
            self.logger.setLevel(logging.CRITICAL)

        self.formatter = logging.Formatter(fmt="%(asctime)s, %(created)f, %(relativeCreated)s, %(threadName)s, %(thread)d, %(msecs)s, %(name)s, %(levelname)s, %(pathname)s, %(filename)s, %(module)s, %(funcName)s, %(processName)s, %(process)d, %(lineno)d, %(message)s",
                                           datefmt="%Y-%m-%d %H:%M:%S")
        self.setFormatter(self.formatter)
        self.logger.addHandler(self)




    def handle(self, record: logging.LogRecord) -> bool:
        try:
            assert isinstance(record, logging.LogRecord)
            self.format(record)
            self.record = record
            self.loglist.append((time.strftime('%Y-%m-%d %H:%M:%S'), self.record.created, self.record.relativeCreated, self.record.threadName, self.record.thread,
                                 self.record.msecs, self.record.name, self.record.levelname,
                                 os.path.abspath(self.record.pathname), self.record.filename, self.record.module, self.record.funcName, self.record.processName,
                                 self.record.process, self.record.lineno, self.record.getMessage()))
            return False
        except NotImplementedError as e:
            self.logger.error("Error NotImplementedError: %s", (str(e)))
        except KeyError as e:
            self.logger.error("Error NotImplementedError: %s", (str(e)))

    def flush(self) -> bool:
        if len(self.loglist) == self.flushamount:
            Database.save_log(self.loglist)
            self.loglist = []
            self.flushamount = 0
            self.close()
        return False

    def save(self, *args, **kwargs):
        if not self.verbose:
            return
        self.factory = logging.getLogRecordFactory()
        logging.setLogRecordFactory(self.factory)
        self.record = self.factory(*args, **kwargs)
        self.logger.info(self.record.getMessage())
        self.handle(self.record)
        self.flush()

if __name__ == '__main__':
    l = Log()
    l.save("Core:", logging.DEBUG, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                              "Length of sentence", None, None)



