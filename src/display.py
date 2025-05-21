import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLineEdit,
    QMessageBox, QLabel, QDialog
)
from PyQt5.QtGui import QPixmap

#test
#

class QRCodeDialog(QDialog):
    def __init__(self, image_path):
        super().__init__()
        self.setWindowTitle("Your QR Code")
        self.setFixedSize(300, 300)

        layout = QVBoxLayout()

        try:
            pixmap = QPixmap(image_path)
            label = QLabel()
            label.setPixmap(pixmap.scaled(250, 250))  # Resize image if needed
            layout.addWidget(label)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not load image: {e}")

        self.setLayout(layout)


class QRApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(100, 100, 750, 750)

        self.layout = QVBoxLayout()

        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Enter text here...")
        self.layout.addWidget(self.entry)

        self.button = QPushButton("Create QR Code")
        self.button.clicked.connect(self.show_warning)
        self.layout.addWidget(self.button)

        self.setLayout(self.layout)

    def show_warning(self):
        text = self.entry.text()
        if text:
            QMessageBox.warning(self, "Warning", f"You entered: {text}")
            dialog = QRCodeDialog("frame.png")  # Change path if needed
            dialog.exec_()
        else:
            QMessageBox.warning(self, "Warning", "Entry is empty!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRApp()
    window.show()
    sys.exit(app.exec_())

