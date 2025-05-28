# Updated File: display.py
# Reason: Adding a 4-module quiet zone.

import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QLineEdit,
    QMessageBox, QLabel, QDialog, QHBoxLayout, QComboBox, QCheckBox, QScrollArea
)
from PyQt5.QtGui import QPixmap, QImage, QColor, QPainter
from PyQt5.QtCore import Qt
from PIL import Image  # Not used in matrix_to_colored_qpixmap directly anymore
import io


def matrix_to_qpixmap(matrix, square_size=5):
    # This function seems less used for the final QR, but if it were, it should also have a quiet zone.
    # For now, focusing on matrix_to_colored_qpixmap which is used in show_qr and slideshow.
    # If this function is to be used for final display, it should be updated similarly.
    height_modules = len(matrix)
    width_modules = len(matrix[0])

    quiet_zone_modules = 4

    # New dimensions including quiet zone
    img_width_pixels = (width_modules + 2 * quiet_zone_modules) * square_size
    img_height_pixels = (height_modules + 2 * quiet_zone_modules) * square_size

    # Using QImage directly for better color handling from the start if needed
    img = QImage(img_width_pixels, img_height_pixels, QImage.Format_Mono)  # Mono for black/white
    img.fill(Qt.white)  # Fill with white (background of quiet zone)

    painter = QPainter(img)  # For drawing rectangles

    for y_module in range(height_modules):
        for x_module in range(width_modules):
            colour = QColor("black") if matrix[y_module][x_module] == 1 else QColor("white")

            # Calculate top-left pixel position, accounting for quiet zone
            pixel_x = (x_module + quiet_zone_modules) * square_size
            pixel_y = (y_module + quiet_zone_modules) * square_size

            painter.fillRect(pixel_x, pixel_y, square_size, square_size, colour)

    painter.end()
    return QPixmap.fromImage(img)


def matrix_to_colored_qpixmap(matrix, square_size=6, foreground_colour_str="black", background_colour_str="white",
                              highlight_map=None):
    height_modules = len(matrix)
    width_modules = len(matrix[0])

    quiet_zone_modules = 4  # Standard quiet zone is 4 modules

    # New dimensions including quiet zone
    img_width_pixels = (width_modules + 2 * quiet_zone_modules) * square_size
    img_height_pixels = (height_modules + 2 * quiet_zone_modules) * square_size

    # Attempt to parse custom colour strings for foreground and background
    try:
        foreground_qcolour = QColor(foreground_colour_str)
        if not foreground_qcolour.isValid():
            print(f"Warning: Invalid foreground colour string '{foreground_colour_str}'. Using default black.")
            foreground_qcolour = QColor("black")
    except Exception as e:
        print(f"Error parsing foreground colour '{foreground_colour_str}': {e}. Using default black.")
        foreground_qcolour = QColor("black")  # Default black

    try:
        background_qcolour = QColor(background_colour_str)
        if not background_qcolour.isValid():
            print(f"Warning: Invalid background colour string '{background_colour_str}'. Using default white.")
            background_qcolour = QColor("white")
    except Exception as e:
        print(f"Error parsing background colour '{background_colour_str}': {e}. Using default white.")
        background_qcolour = QColor("white")  # Default white

    img = QImage(img_width_pixels, img_height_pixels, QImage.Format_RGB888)
    img.fill(background_qcolour.rgb())  # Fill entire image with background (this creates the quiet zone)

    for y_module in range(height_modules):
        for x_module in range(width_modules):
            current_colour_q = None  # QColor object

            # Check if the current cell should be highlighted
            if highlight_map and (y_module, x_module) in highlight_map:
                try:
                    highlight_qcolour_temp = QColor(highlight_map[(y_module, x_module)])
                    if highlight_qcolour_temp.isValid():
                        current_colour_q = highlight_qcolour_temp
                    else:
                        print(f"Warning: Invalid highlight colour '{highlight_map[(y_module, x_module)]}'.")
                except Exception as e:
                    print(f"Error parsing highlight colour '{highlight_map[(y_module, x_module)]}': {e}.")

            # If not highlighted or highlight colour was invalid, use foreground/background
            if current_colour_q is None:
                cell_value = matrix[y_module][x_module] if matrix[y_module][
                                                               x_module] is not None else 0  # Treat None as 0 (background)
                current_colour_q = foreground_qcolour if cell_value == 1 else background_qcolour

            # Calculate top-left pixel position for this module, accounting for quiet zone offset
            pixel_x_start = (x_module + quiet_zone_modules) * square_size
            pixel_y_start = (y_module + quiet_zone_modules) * square_size

            # Draw the module (square_size x square_size pixels)
            # This is inefficient, QPainter.fillRect would be better.
            for dy in range(square_size):
                for dx in range(square_size):
                    img.setPixel(pixel_x_start + dx, pixel_y_start + dy, current_colour_q.rgb())

    # Optimization: Using QPainter for drawing rectangles (modules)
    # Re-implementing with QPainter for efficiency:
    img_opt = QImage(img_width_pixels, img_height_pixels, QImage.Format_RGB888)
    img_opt.fill(background_qcolour)  # Fill with background color for quiet zone

    painter = QPainter(img_opt)

    for y_module in range(height_modules):
        for x_module in range(width_modules):
            current_draw_qcolour = None

            if highlight_map and (y_module, x_module) in highlight_map:
                try:
                    highlight_qcolour_temp = QColor(highlight_map[(y_module, x_module)])
                    if highlight_qcolour_temp.isValid():
                        current_draw_qcolour = highlight_qcolour_temp
                except Exception:  # nosec
                    pass  # Error already printed if verbose

            if current_draw_qcolour is None:
                cell_value = matrix[y_module][x_module] if matrix[y_module][x_module] is not None else 0
                current_draw_qcolour = foreground_qcolour if cell_value == 1 else background_qcolour

            pixel_x = (x_module + quiet_zone_modules) * square_size
            pixel_y = (y_module + quiet_zone_modules) * square_size

            # Only draw if not background (unless highlighted with background color, which is odd)
            if current_draw_qcolour != background_qcolour:
                painter.fillRect(pixel_x, pixel_y, square_size, square_size, current_draw_qcolour)
            elif highlight_map and (y_module, x_module) in highlight_map:  # Ensure highlighted background still drawn
                painter.fillRect(pixel_x, pixel_y, square_size, square_size, current_draw_qcolour)

    painter.end()
    return QPixmap.fromImage(img_opt)


class QRCodeDialog(QDialog):
    def __init__(self, pixmap):
        super().__init__()
        self.setWindowTitle("Your QR Code")
        # Adjust dialog size to better fit pixmap with quiet zone
        # Pixmap includes quiet zone, so scale it directly.
        # Let the pixmap scaling in QLabel handle the display size.
        # Dialog size should be slightly larger than the scaled pixmap.
        scaled_width = 300
        scaled_height = 300
        self.setFixedSize(scaled_width + 40, scaled_height + 40)  # Add some padding

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)  # Center the label

        label = QLabel()
        label.setPixmap(pixmap.scaled(scaled_width, scaled_height, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        label.setAlignment(Qt.AlignCenter)  # Center pixmap in label
        layout.addWidget(label)

        self.setLayout(layout)


class SettingsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Settings")
        layout = QVBoxLayout()

        # Two QLineEdit for custom colour input
        self.foreground_colour_input = QLineEdit()
        self.foreground_colour_input.setPlaceholderText("e.g., 'black', '#000000', 'rgb(0,0,0)'")
        layout.addWidget(QLabel("Foreground Colour:"))
        layout.addWidget(self.foreground_colour_input)

        self.background_colour_input = QLineEdit()
        self.background_colour_input.setPlaceholderText("e.g., 'white', '#FFFFFF', 'rgb(255,255,255)'")
        layout.addWidget(QLabel("Background Colour:"))
        layout.addWidget(self.background_colour_input)

        self.slideshow_checkbox = QCheckBox("Enable Step-by-Step Slideshow")
        layout.addWidget(self.slideshow_checkbox)

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self._validate_and_accept)
        layout.addWidget(self.ok_button)

        self.setLayout(layout)

    def _validate_and_accept(self):
        fg_colour = self.foreground_colour_input.text().strip().lower()
        bg_colour = self.background_colour_input.text().strip().lower()

        qfg_colour = QColor(fg_colour)
        qbg_colour = QColor(bg_colour)

        if not qfg_colour.isValid():
            QMessageBox.warning(self, "Invalid Colour", "Foreground colour is not a valid colour string.")
            return
        if not qbg_colour.isValid():
            QMessageBox.warning(self, "Invalid Colour", "Background colour is not a valid colour string.")
            return

        if qfg_colour.rgb() == qbg_colour.rgb():
            QMessageBox.warning(self, "Colour Error", "Foreground and Background colours cannot be the same.")
            return

        self.accept()


class SlideshowOverviewDialog(QDialog):
    def __init__(self, steps_data, final_matrix_for_display, foreground_colour,
                 background_colour):  # final_matrix_for_display
        super().__init__()
        self.setWindowTitle("QR Code Generation Steps")
        self.setMinimumSize(1200, 750)

        main_layout = QVBoxLayout()
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        content_widget = QWidget()
        horizontal_layout = QHBoxLayout(content_widget)
        horizontal_layout.setAlignment(Qt.AlignLeft | Qt.AlignTop)

        for step in steps_data:
            step_matrix = step["matrix"]
            step_title = step["title"]
            highlight_map = step.get("highlight_map")

            step_v_layout = QVBoxLayout()
            step_v_layout.setAlignment(Qt.AlignCenter)

            pixmap = matrix_to_colored_qpixmap(
                step_matrix, square_size=6,  # Default square size for steps
                foreground_colour_str=foreground_colour,
                background_colour_str=background_colour,
                highlight_map=highlight_map
            )
            image_label = QLabel()
            # Ensure step images are not overly large, maintain aspect ratio
            image_label.setPixmap(
                pixmap.scaled(220, 220, Qt.KeepAspectRatio, Qt.SmoothTransformation))  # Increased size for steps
            step_v_layout.addWidget(image_label)

            title_label = QLabel(step_title)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setWordWrap(True)
            step_v_layout.addWidget(title_label)
            horizontal_layout.addLayout(step_v_layout)

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)

        separator = QLabel()
        separator.setFrameShape(QLabel.HLine)
        separator.setFrameShadow(QLabel.Sunken)
        main_layout.addWidget(separator)

        final_label_layout = QVBoxLayout()
        final_label_layout.setAlignment(Qt.AlignCenter)
        final_title_label = QLabel("Final QR Code")
        final_title_label.setAlignment(Qt.AlignCenter)
        final_title_label.setStyleSheet("font-weight: bold; font-size: 16px;")
        final_label_layout.addWidget(final_title_label)

        final_pixmap = matrix_to_colored_qpixmap(
            final_matrix_for_display, square_size=8,  # Larger square size for final display
            foreground_colour_str=foreground_colour,
            background_colour_str=background_colour
        )
        final_image_label = QLabel()
        final_image_label.setPixmap(
            final_pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        final_label_layout.addWidget(final_image_label)
        main_layout.addLayout(final_label_layout)
        self.setLayout(main_layout)


class QRApp(QWidget):
    # ... (QRApp class remains largely the same, ensure QPainter is imported if not already for matrix_to_qpixmap)
    # Need to import QPainter in display.py
    # from PyQt5.QtGui import QPixmap, QImage, QColor, QPainter
    # Ah, QPainter is part of QtGui. Good.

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
        self.warning_label.setStyleSheet("color: red; font-weight: bold;")  # Corrected 'colour' to 'color' for CSS
        self.layout.addWidget(self.warning_label)

        self.button = QPushButton("Create QR Code")
        self.button.clicked.connect(self.generate_qr_code)
        self.layout.addWidget(self.button)

        self.exit_button = QPushButton("Exit")
        self.exit_button.clicked.connect(self.close)
        self.layout.addWidget(self.exit_button)

        self.setLayout(self.layout)

    def generate_qr_code(self):
        pass  # To be overridden

# No main execution block in display.py as it's a module