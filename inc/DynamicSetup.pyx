# setup_wizard.pyx
from cython cimport boundscheck, wraparound
from pynput import mouse, keyboard
from pynput.mouse import Listener
from pynput.keyboard import Key
import pyperclip as pc
import sys
import argparse
import time
from MyModule import Mouse

cdef class SetupWizard:
    # ... (rest of your class)
    
    cdef void setup(self):
        with Listener(on_click=self.on_click) as m:
            m.join()

    cdef void key_confirm(self):
        with Listener(on_press=self.on_press) as k:
            k.join()

    cdef void on_press(self, key):
        if key == Key.space:
            self.running = not self.running
            self.cordinateList = []
            self.i = 1
            return False
        elif key == Key.esc:
            self.exiting = True
            return False

    cdef void on_click(self, x, y, button, pressed):
        if pressed and button == mouse.Button.left:
            if self.i <= self.max and self.running:
                print([x, y])
                self.cordinateList.append([x, y])
                self.i += 1
            else:
                self.running = not self.running
                return False

    cdef void enterPin(self, list pin):
        for p in pin:
            if self.running:
                i = int(p)
                self.m.x = self.pincodeList[i][0]
                self.m.y = self.pincodeList[i][1]
                self.m.mouseAction()
                time.sleep(2)

# Add your if __name__ == '__main__': block here

# setup_wizard.py
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argumenten voor dit leipe programma")
    parser.add_argument('-cf', '--configfile', required=True, type=str,
                        help="Het pad naar de cordinaten bestand gemaakt met setup_wizard.py")
    parser.add_argument('-R', '--completereinstall', required=False, action='store_true')
    args = parser.parse_args()
    setup_wizard = SetupWizard(args.configfile, args.completereinstall)
