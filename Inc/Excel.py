import pandas as pd

class Excel:

    filename = ""
    collum = ""
    data = list()

    def __init__(self, filename, collum):
        self.filename = filename
        self.collum = collum

    def loadXL(self):
        self.data = pd.read_excel(self.filename, usecols=self.collum).values.tolist()

        