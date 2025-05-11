import threading
import logging
import logging.config

from inc.Core import Core
from inc.Log import Log

class ThreadLogger(logging.Filter):

    log = None
    logger = None
    objfilter = None
    name = ""

    def __init__(self, name):
        super().__init__(name)
        self.log = Log.Log(Core.Core.verbose)
        self.name = name

    def filter(self, record: logging.LogRecord) -> bool:
        return record.threadName == self.name

    def start(self, thread_name):
        self.log.setLevel(logging.ERROR)
        self.log.setFormatter(Log.Log.formatter)
        self.log.addFilter(self)
        self.logger = logging.getLogger()
        self.logger.addHandler(self.log)
        return self.log

    def stop(self):
        logging.getLogger().removeHandler(self.log)
        self.log.close()
