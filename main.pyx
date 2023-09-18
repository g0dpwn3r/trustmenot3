# main_cython.pyx

# Import statements
from pynput import keyboard
from pynput.keyboard import Key

cimport logging
cimport os
cimport Core
cimport Log

cdef Log.Log log = None

cdef on_press(key):
    global log
    log = Log.Log()

    if key == Key.space:
        log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Hij neemt even  pauze (running) %r",
                 [Core.Core.running], None)
        Core.Core.running = not Core.Core.running
    elif key == Key.esc:
        print(log)
        log.save("Main:", logging.CRITICAL, os.path.basename(__file__), getframeinfo(currentframe()).lineno,
                     "Hij stop ermee (exiting)",
                 [Core.Core.exiting], None)
        Core.Core.exiting = True
        return False

cdef main():
    # Your main function code remains the same, without Cython annotations
    # ...

if __name__ == '__main__':
    main()
