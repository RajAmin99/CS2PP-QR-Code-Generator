import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLineEdit,
    QMessageBox, QLabel, QDialog, QHBoxLayout
)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt
from PIL import Image
import io


def matrix_to_qpixmap(matrix, square_size=5):
    height = len(matrix)
    width = len(matrix[0])
    img = Image.new("1", (width * square_size, height * square_size), 1)  # 1 = white

    for y in range(height):
        for x in range(width):
            color = 0 if matrix[y][x] == 1 else 1  # 0 = black, 1 = white
            for dy in range(square_size):
                for dx in range(square_size):
                    img.putpixel((x * square_size + dx, y * square_size + dy), color)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qt_image = QImage.fromData(buf.getvalue())
    return QPixmap.fromImage(qt_image)


class QRCodeDialog(QDialog):
    def __init__(self, pixmap):
        super().__init__()
        self.setWindowTitle("Your QR Code")
        self.setFixedSize(300, 300)

        layout = QVBoxLayout()

        label = QLabel()
        label.setPixmap(pixmap.scaled(250, 250, Qt.KeepAspectRatio))
        layout.addWidget(label)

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

        self.warning_label = QLabel(
            "Be careful: QR codes can lead to phishing scams or malicious links."
        )
        self.warning_label.setStyleSheet("color: red; font-weight: bold;")
        self.layout.addWidget(self.warning_label)

        self.button = QPushButton("Create QR Code")
        self.button.clicked.connect(self.generate_qr_code)
        self.layout.addWidget(self.button)

        self.exit_button = QPushButton("Exit")
        self.exit_button.clicked.connect(self.close)
        self.layout.addWidget(self.exit_button)

        self.setLayout(self.layout)

    def generate_qr_code(self):
        text = self.entry.text()
        if not text:
            QMessageBox.warning(self, "Warning", "Entry is empty!")
            return

        # Show Yes/No confirmation dialog
        reply = QMessageBox.question(
            self,
            "Security Warning",
            "QR codes can potentially lead to phishing scams or malicious content.\n\n"
            "Are you sure you want to generate and scan this code?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        """
        # Test Matrix
        if reply == QMessageBox.Yes:
            qr_matrix = [
                [1, 0, 1, 1, 0],
                [0, 1, 0, 0, 1],
                [1, 0, 1, 1, 0],
                [0, 1, 0, 0, 1],
                [1, 0, 1, 1, 0],
            ]
            pixmap = matrix_to_qpixmap(qr_matrix, square_size=5)
            dialog = QRCodeDialog(pixmap)
            dialog.exec_()
        """


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRApp()
    window.show()
    sys.exit(app.exec_())
"""
