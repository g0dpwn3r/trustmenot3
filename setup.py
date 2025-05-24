import sys
from setuptools import setup, Extension
from setuptools.command.build_ext import build_ext as _build_ext

# Check for Cython
try:
    from Cython.Build import cythonize
except ImportError:
    print("Cython is not installed.  Please install it using 'pip install Cython'")
    # If Cython is not installed, you can still try to compile from C,
    # but it's likely to fail if you don't have the .c files.  For a clean
    # setup, Cython is required.
    use_cython = False
else:
    use_cython = True

# Define extensions based on whether Cython is available
if use_cython:
    extensions = [
        Extension("inc.Core", ["inc/Core.pyx"]),
        Extension("inc.Database", ["inc/Database.pyx"]),
        Extension("inc.DynamicSetup", ["inc/DynamicSetup.pyx"]),
        Extension("inc.Excel", ["inc/Excel.pyx"]),
        Extension("inc.GenDB", ["inc/GenDB.pyx"]),
        Extension("inc.Graphics", ["inc/Graphics.pyx"]),
        Extension("inc.Log", ["inc/Log.pyx"]),
        Extension("inc.Mouse", ["inc/Mouse.pyx"]),
        Extension("inc.SetupWizard", ["inc/SetupWizard.pyx"]),
        Extension("inc.ThreadLogger", ["inc/ThreadLogger.pyx"]),
        Extension("inc.Window", ["inc/Window.pyx"]),
        Extension("inc.__init__", ["inc/__init__.pyx"]),
    ]
    extensions = cythonize(extensions)  # Use cythonize only if Cython is available
else:
    extensions = [  # These will only work if the .c files already exist
        Extension("inc.Core", ["inc/Core.c"]),
        Extension("inc.Database", ["inc/Database.c"]),
        Extension("inc.DynamicSetup", ["inc/DynamicSetup.c"]),
        Extension("inc.Excel", ["inc/Excel.c"]),
        Extension("inc.GenDB", ["inc/GenDB.c"]),
        Extension("inc.Graphics", ["inc/Graphics.c"]),
        Extension("inc.Log", ["inc/Log.c"]),
        Extension("inc.Mouse", ["inc/Mouse.c"]),
        Extension("inc.SetupWizard", ["inc/SetupWizard.c"]),
        Extension("inc.ThreadLogger", ["inc/ThreadLogger.c"]),
        Extension("inc.Window", ["inc/Window.c"]),
        Extension("inc.__init__", ["inc/__init__.c"]),
    ]

# Include your requirements
install_requires = [
    "pyperclip",
    "pynput",
    "mysql-connector-python",
    "pandas",
    "matplotlib",
    "pyautogui",
    "numpy",
    "pytesseract",
    "mouse",
    "openpyxl",
    "xlrd",
    "mss",
    "Pillow",
    "opencv-python",
    "pywin32",
    "varname",
    "cython",  # Keep cython here, it is needed to build
    "Xlib",
    "pygetwindow",
    "pyinstaller",
]

# Data files (fonts, images, etc.) -  Corrected data_files structure.
data_files = [
    ('matplotlib', ['mpl-data/*.*', 'mpl-data/fonts/**/*', 'mpl-data/stylelib/*']),
    ('cv2', ['cv2/data/*.*']),  # Corrected path
    ('PIL', ['PIL/*.*']),
    ('pytesseract', ['pytesseract/*.*']),
    ('pywin32', ['pywin32/*.*', 'pywin32/win32/*.*', 'pywin32/lib/*.*']), #added pywin32 data
    ('inc', ['inc/*.*'])
]

class build_ext(_build_ext):
    def build_extensions(self):
        # Ensure Cython is installed before attempting to build any Cython extensions.
        try:
            import Cython
        except ImportError:
            if use_cython: # Only raise if use_cython is True
                raise ImportError("Cython is required to build this project.")
        super().build_extensions()

# Setup function
setup(
    name="TrustMeNot3",
    version="1.0",
    description="A bitcoin hack",
    author="G0DPWN3R",
    packages=["inc", "other_packages"],  # List all your packages here
    install_requires=install_requires,
    ext_modules=extensions,  # Use the extensions variable
    data_files=data_files,
    cmdclass={'build_ext': build_ext},
    include_package_data=True, # Include non-python files
)
