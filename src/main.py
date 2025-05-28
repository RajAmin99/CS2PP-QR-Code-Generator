#!python3

import sys
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QDialog, QVBoxLayout, QLabel,
    QComboBox, QCheckBox, QPushButton, QHBoxLayout, QScrollArea, QWidget, QLineEdit
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QImage, QPixmap
from display import QRApp, QRCodeDialog
from ECC import ErrorCorrectionEngine
from MatrixBuilder import (
    build_matrix, add_finder_pattern, add_separators, add_timing_patterns,
    add_dark_module, add_reserved_areas, add_alignment_pattern, add_data_bits
)  # Import individual functions from MatrixBuilder
import DataEncoding
from Format_String_Generator import *

Encoder = DataEncoding.Encoder()
ecc_engine = ErrorCorrectionEngine()


def matrix_to_colored_qpixmap(matrix, square_size=6, dark_color_str="black", light_color_str="white"):
    height = len(matrix)
    width = len(matrix[0])

    # Attempt to parse custom color strings
    try:
        dark_qcolor = QColor(dark_color_str)
        if not dark_qcolor.isValid():
            print(f"Warning: Invalid dark color string '{dark_color_str}'. Using default black.")
            dark_qcolor = QColor("black")
        dark = (dark_qcolor.red(), dark_qcolor.green(), dark_qcolor.blue())
    except Exception as e:
        print(f"Error parsing dark color '{dark_color_str}': {e}. Using default black.")
        dark = (0, 0, 0)  # Default black

    try:
        light_qcolor = QColor(light_color_str)
        if not light_qcolor.isValid():
            print(f"Warning: Invalid light color string '{light_color_str}'. Using default white.")
            light_qcolor = QColor("white")
        light = (light_qcolor.red(), light_qcolor.green(), light_qcolor.blue())
    except Exception as e:
        print(f"Error parsing light color '{light_color_str}': {e}. Using default white.")
        light = (255, 255, 255)  # Default white

    img = QImage(width * square_size, height * square_size, QImage.Format_RGB888)
    for y in range(height):
        for x in range(width):
            # Ensure matrix[y][x] is not None for coloring
            # If a cell is None (not yet filled in during a step), default to light color
            cell_value = matrix[y][x] if matrix[y][x] is not None else 0
            color = dark if cell_value == 1 else light
            for dy in range(square_size):
                for dx in range(square_size):
                    img.setPixel(x * square_size + dx, y * square_size + dy, QColor(*color).rgb())

    return QPixmap.fromImage(img)


class SettingsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Settings")
        layout = QVBoxLayout()

        # Two QLineEdit for custom color input
        self.dark_color_input = QLineEdit()
        self.dark_color_input.setPlaceholderText("e.g., 'black', '#000000', 'rgb(0,0,0)'")
        layout.addWidget(QLabel("Dark Module Color:"))
        layout.addWidget(self.dark_color_input)

        self.light_color_input = QLineEdit()
        self.light_color_input.setPlaceholderText("e.g., 'white', '#FFFFFF', 'rgb(255,255,255)'")
        layout.addWidget(QLabel("Light Module Color:"))
        layout.addWidget(self.light_color_input)

        # Removed module shape options
        # self.shape_combo = QComboBox()
        # self.shape_combo.addItems(["Squares", "Circles"])  # Not implemented visually yet
        # layout.addWidget(QLabel("Module Shape:"))
        # layout.addWidget(self.shape_combo)

        self.slideshow_checkbox = QCheckBox("Enable Step-by-Step Slideshow")
        layout.addWidget(self.slideshow_checkbox)

        self.ok_button = QPushButton("OK")
        self.ok_button.clicked.connect(self.accept)
        layout.addWidget(self.ok_button)

        self.setLayout(layout)


class SlideshowOverviewDialog(QDialog):
    def __init__(self, steps_data, final_matrix, dark_color, light_color):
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

            # Create a vertical layout for each step (image + label)
            step_v_layout = QVBoxLayout()
            step_v_layout.setAlignment(Qt.AlignCenter)

            # Create QLabel for the image
            # Increased square_size and scaled dimensions for better visibility and to prevent cropping
            pixmap = matrix_to_colored_qpixmap(step_matrix, square_size=6, dark_color_str=dark_color,
                                               light_color_str=light_color)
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

        final_pixmap = matrix_to_colored_qpixmap(final_matrix, square_size=8, dark_color_str=dark_color,
                                                 light_color_str=light_color)  # Larger square_size
        final_image_label = QLabel()
        final_image_label.setPixmap(
            final_pixmap.scaled(300, 300, Qt.KeepAspectRatio, Qt.SmoothTransformation))  # Larger scaled size
        final_label_layout.addWidget(final_image_label)

        main_layout.addLayout(final_label_layout)

        self.setLayout(main_layout)


class FullQRApp(QRApp):
    def __init__(self):
        super().__init__()
        # Set the main window's initial size
        self.setGeometry(100, 100, 800, 600)  # Increased main window size

        # Add ECC level selection
        self.ecc_label = QLabel("ECC Level:")
        self.ecc_combo = QComboBox()
        self.ecc_combo.addItems(["L", "M"])  # Low and Medium ECC levels

        ecc_layout = QHBoxLayout()
        ecc_layout.addWidget(self.ecc_label)
        ecc_layout.addWidget(self.ecc_combo)
        self.layout.insertLayout(1, ecc_layout)  # Insert after entry field

        self.settings_button = QPushButton("Settings")
        self.settings_button.clicked.connect(self.open_settings)
        self.layout.insertWidget(3, self.settings_button)  # Insert after warning_label

        self.settings = {
            "dark_color": "black",
            "light_color": "white",
            "slideshow": False
        }

    def open_settings(self):
        dialog = SettingsDialog()
        # Set initial values in settings dialog based on current settings
        dialog.dark_color_input.setText(self.settings["dark_color"])
        dialog.light_color_input.setText(self.settings["light_color"])
        dialog.slideshow_checkbox.setChecked(self.settings["slideshow"])

        if dialog.exec_():
            self.settings = {
                "dark_color": dialog.dark_color_input.text(),
                "light_color": dialog.light_color_input.text(),
                "slideshow": dialog.slideshow_checkbox.isChecked()
            }

    def generate_qr_code(self):
        text = self.entry.text()
        if not text:
            QMessageBox.warning(self, "Warning", "Entry is empty!")
            return

        # Confirm user wants to proceed
        reply = QMessageBox.question(
            self,
            "Security Warning",
            "QR codes can lead to malicious links.\n"
            "Generate and view this code?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            # 1. Encode the text
            data_codewords = Encoder.encode_data(text)
            current_version = Encoder.version  # Get the version determined by the encoder

            # Get selected ECC level
            selected_ecc_level = self.ecc_combo.currentText()
            # Update ecc_config for the detected version
            ecc_engine.ecc_config[current_version]["ecc_level"] = selected_ecc_level

            # 2. Generate ECC
            blocks = ecc_engine.generate_ecc(bytearray(data_codewords))  # Pass bytearray to ecc_engine

            # 3. Build matrix (final version for display or slideshow steps)
            final_matrix, protected_areas = build_matrix(blocks)
            mask_result = ecc_engine.evaluate_masks(final_matrix, protected_areas)
            final_matrix = mask_result["masked_matrix"]
            format_str = format_str_generator(ecl=blocks["ecc_level"], maskNo=mask_result["best_mask"])
            addFormatStr(final_matrix, format_str)

            if self.settings["slideshow"]:
                # Pass all necessary data to the slideshow function
                self.show_matrix_slideshow_overview(
                    text, current_version, selected_ecc_level, mask_result["best_mask"], final_matrix
                )
            else:
                self.show_qr(final_matrix)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            print(f"Error generating QR code: {e}")

    def show_qr(self, matrix):
        pixmap = matrix_to_colored_qpixmap(
            matrix, square_size=6,
            dark_color_str=self.settings["dark_color"],
            light_color_str=self.settings["light_color"]
        )
        dialog = QRCodeDialog(pixmap)
        dialog.exec_()

    def show_matrix_slideshow_overview(self, text, current_version, ecc_level, best_mask, final_matrix):
        steps = []

        # Determine matrix dimension based on version
        matrix_dimension = 21 + (current_version - 1) * 4

        # Step 1: Empty Matrix
        empty_matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
        steps.append({"title": "Step 1: Empty Matrix", "matrix": [row[:] for row in empty_matrix]})

        # Initialize a working matrix and protected areas for step-by-step building
        working_matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
        protected_areas = set()

        # Step 2: Add Finder Patterns
        working_matrix, protected_areas = add_finder_pattern(working_matrix, 0, 0, protected_areas)
        working_matrix, protected_areas = add_finder_pattern(working_matrix, 0, matrix_dimension - 7, protected_areas)
        working_matrix, protected_areas = add_finder_pattern(working_matrix, matrix_dimension - 7, 0, protected_areas)
        steps.append({"title": "Step 2: Finder Patterns", "matrix": [row[:] for row in working_matrix]})

        # Step 3: Add Separators
        working_matrix, protected_areas = add_separators(working_matrix, protected_areas)
        steps.append({"title": "Step 3: Separators", "matrix": [row[:] for row in working_matrix]})

        # Step 4: Add Timing Patterns
        working_matrix, protected_areas = add_timing_patterns(working_matrix, protected_areas)
        steps.append({"title": "Step 4: Timing Patterns", "matrix": [row[:] for row in working_matrix]})

        # Step 5: Add Dark Module
        working_matrix, protected_areas = add_dark_module(working_matrix, current_version, protected_areas)
        steps.append({"title": "Step 5: Dark Module", "matrix": [row[:] for row in working_matrix]})

        # Step 6: Add Reserved Areas
        working_matrix, protected_areas = add_reserved_areas(working_matrix, protected_areas)
        steps.append({"title": "Step 6: Reserved Areas", "matrix": [row[:] for row in working_matrix]})

        # Step 7: Add Alignment Pattern (if version >= 2)
        if current_version >= 2:
            working_matrix, protected_areas = add_alignment_pattern(working_matrix, protected_areas)
            steps.append({"title": "Step 7: Alignment Pattern", "matrix": [row[:] for row in working_matrix]})
        else:
            # If not version 2+, still add a placeholder step for consistency
            steps.append(
                {"title": "Step 7: (No Alignment Pattern for V1)", "matrix": [row[:] for row in working_matrix]})

        # Prepare data bits for placement
        data_codewords = Encoder.encode_data(text)
        blocks = ecc_engine.generate_ecc(bytearray(data_codewords))
        full_codewords = bytearray(list(blocks['data']) + list(blocks['ecc_codewords']))
        binary_str = ''.join(format(b, '08b') for b in full_codewords)

        # Step 8: Add Data Bits (Full)
        # This step shows the matrix with all data bits filled in
        data_filled_matrix = add_data_bits([row[:] for row in working_matrix], binary_str, set(protected_areas))
        steps.append({"title": "Step 8: Data Bits", "matrix": [row[:] for row in data_filled_matrix]})

        # Step 9: Add Format String
        format_str = format_str_generator(ecl=ecc_level, maskNo=best_mask)
        matrix_with_format = addFormatStr([row[:] for row in data_filled_matrix], format_str)
        steps.append({"title": "Step 9: Format String", "matrix": [row[:] for row in matrix_with_format]})

        # Step 10: Apply Masking (Final QR Code)
        # The final_matrix passed to this function already has masking and format string applied correctly.
        # We just need to add it as the last step in the slideshow.
        steps.append({"title": "Step 10: Masking Applied (Final)", "matrix": [row[:] for row in final_matrix]})

        # Display all steps in the new overview dialog
        overview_dialog = SlideshowOverviewDialog(
            steps, final_matrix,
            dark_color=self.settings["dark_color"],
            light_color=self.settings["light_color"]
        )
        overview_dialog.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FullQRApp()
    window.show()
    sys.exit(app.exec_())
