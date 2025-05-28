import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLineEdit,
    QMessageBox, QLabel, QDialog, QHBoxLayout, QComboBox, QCheckBox, QScrollArea
)
from PyQt5.QtGui import QPixmap, QImage, QColor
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


def matrix_to_colored_qpixmap(matrix, square_size=6, foreground_color_str="black", background_color_str="white",
                              highlight_map=None):
    height = len(matrix)
    width = len(matrix[0])

    # Attempt to parse custom color strings for foreground and background
    try:
        foreground_qcolor = QColor(foreground_color_str)
        if not foreground_qcolor.isValid():
            print(f"Warning: Invalid foreground color string '{foreground_color_str}'. Using default black.")
            foreground_qcolor = QColor("black")
        foreground = (foreground_qcolor.red(), foreground_qcolor.green(), foreground_qcolor.blue())
    except Exception as e:
        print(f"Error parsing foreground color '{foreground_color_str}': {e}. Using default black.")
        foreground = (0, 0, 0)  # Default black

    try:
        background_qcolor = QColor(background_color_str)
        if not background_qcolor.isValid():
            print(f"Warning: Invalid background color string '{background_color_str}'. Using default white.")
            background_qcolor = QColor("white")
        background = (background_qcolor.red(), background_qcolor.green(), background_qcolor.blue())
    except Exception as e:
        print(f"Error parsing background color '{background_color_str}': {e}. Using default white.")
        background = (255, 255, 255)  # Default white

    img = QImage(width * square_size, height * square_size, QImage.Format_RGB888)
    for y in range(height):
        for x in range(width):
            current_color_rgb = None

            # Check if the current cell should be highlighted
            if highlight_map and (y, x) in highlight_map:
                try:
                    highlight_qcolor = QColor(highlight_map[(y, x)])
                    if highlight_qcolor.isValid():
                        current_color_rgb = (highlight_qcolor.red(), highlight_qcolor.green(), highlight_qcolor.blue())
                    else:
                        print(f"Warning: Invalid highlight color '{highlight_map[(y, x)]}'. Using default black.")
                except Exception as e:
                    print(f"Error parsing highlight color '{highlight_map[(y, x)]}': {e}. Using default black.")

            # If not highlighted or highlight color was invalid, use foreground/background
            if current_color_rgb is None:
                cell_value = matrix[y][x] if matrix[y][x] is not None else 0
                current_color_rgb = foreground if cell_value == 1 else background

            for dy in range(square_size):
                for dx in range(square_size):
                    img.setPixel(x * square_size + dx, y * square_size + dy, QColor(*current_color_rgb).rgb())

    return QPixmap.fromImage(img)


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


class SettingsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Settings")
        layout = QVBoxLayout()

        # Two QLineEdit for custom color input
        self.foreground_color_input = QLineEdit()
        self.foreground_color_input.setPlaceholderText("e.g., 'black', '#000000', 'rgb(0,0,0)'")
        layout.addWidget(QLabel("Foreground Color:"))
        layout.addWidget(self.foreground_color_input)

        self.background_color_input = QLineEdit()
        self.background_color_input.setPlaceholderText("e.g., 'white', '#FFFFFF', 'rgb(255,255,255)'")
        layout.addWidget(QLabel("Background Color:"))
        layout.addWidget(self.background_color_input)

        self.slideshow_checkbox = QCheckBox("Enable Step-by-Step Slideshow")
        layout.addWidget(self.slideshow_checkbox)

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        layout.addWidget(self.ok_button)

        self.setLayout(layout)


class SlideshowOverviewDialog(QDialog):
    def __init__(self, steps_data, final_matrix, foreground_color, background_color):
        super().__init__()
        self.setWindowTitle("QR Code Generation Steps")
        self.setMinimumSize(1200, 750)  # Increased minimum size for better display

        main_layout = QVBoxLayout()

        # Horizontal scroll area for the steps
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        content_widget = QWidget()
        horizontal_layout = QHBoxLayout(content_widget)
        horizontal_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)  # Align content to top-left

        for step in steps_data:
            step_matrix = step["matrix"]
            step_title = step["title"]
            highlight_map = step.get("highlight_map")  # Get highlight map if present

            # Create a vertical layout for each step (image + label)
            step_v_layout = QVBoxLayout()
            step_v_layout.setAlignment(Qt.AlignCenter)

            # Create QLabel for the image
            # Pass highlight_map to the pixmap function
            pixmap = matrix_to_colored_qpixmap(
                step_matrix, square_size=6,
                foreground_color_str=foreground_color,
                background_color_str=background_color,
                highlight_map=highlight_map
            )
            image_label = QLabel()
            image_label.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            step_v_layout.addWidget(image_label)

            # Create QLabel for the title
            title_label = QLabel(step_title)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setWordWrap(True)  # Allow text to wrap
            step_v_layout.addWidget(title_label)

            horizontal_layout.addLayout(step_v_layout)

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

        # Add a separator line
        separator = QLabel()
        separator.setFrameShape(QLabel.HLine)
        separator.setFrameShadow(QLabel.Sunken)
        main_layout.addWidget(separator)

        # Display the final outcome underneath, slightly bigger
        final_label_layout = QVBoxLayout()
        final_label_layout.setAlignment(Qt.AlignCenter)

        final_title_label = QLabel("Final QR Code")
        final_title_label.setAlignment(Qt.AlignCenter)
        final_title_label.setStyleSheet("font-weight: bold; font-size: 16px;")
        final_label_layout.addWidget(final_title_label)

        final_pixmap = matrix_to_colored_qpixmap(final_matrix, square_size=8, foreground_color_str=foreground_color,
                                                 background_color_str=background_color)  # Larger square_size
        final_image_label = QLabel()
        final_image_label.setPixmap(
            final_pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))  # Larger scaled size
        final_label_layout.addWidget(final_image_label)

        main_layout.addLayout(final_label_layout)

        self.setLayout(main_layout)


class QRApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(100, 100, 750, 750)  # Default size, will be overridden by FullQRApp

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
        # This method will be overridden by FullQRApp
        pass


"""
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRApp()
    window.show()
    sys.exit(app.exec_())
"""
    