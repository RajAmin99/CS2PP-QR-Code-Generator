#! python3

# This is for import statements (from our individual code documents)
import DataEncoding
import ECC
import display as gui
from MatrixBuilder import *
import sys

# This is for the GUI import, which will be used to display the QR code
def GUI():
    app = gui.QApplication(sys.argv)
    window = gui.QRApp()
    window.show()
    sys.exit(app.exec_())


Encoder = DataEncoding.Encoder()
ErrorCorrectionEngine = ECC.ErrorCorrectionEngine()


# This is the main function/loop where everything final will be executed/handled
# Importing the necessary classes from the modules
def main():
    build_matrix(testdata2)

    # import display module and run GUI, things still need to be returned TO the GUI to display things
    GUI()


if __name__ == "__main__":
    main()
