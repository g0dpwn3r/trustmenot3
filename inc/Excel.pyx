# excel.pyx
import pandas as pd
from libcpp.vector import vector

cdef class Excel:
    cdef str filename
    cdef list collum
    cdef vector[list] data

    def __init__(self, str filename, list collum):
        self.filename = filename
        self.collum = collum

    def loadXL(self):
        self.data = pd.read_excel(self.filename, usecols=self.collum).values.tolist()
