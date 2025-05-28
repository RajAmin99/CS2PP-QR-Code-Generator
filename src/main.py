#!python3

import sys
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QDialog, QVBoxLayout, QLabel,
    QComboBox, QCheckBox, QPushButton, QHBoxLayout, QScrollArea, QWidget, QLineEdit
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QImage, QPixmap
# Import display-related classes and functions from display.py
from display import QRApp, QRCodeDialog, SettingsDialog, SlideshowOverviewDialog, matrix_to_colored_qpixmap
from ECC import ErrorCorrectionEngine
from MatrixBuilder import (
    build_matrix, add_finder_pattern, add_separators, add_timing_patterns,
    add_dark_module, add_reserved_areas, add_alignment_pattern, add_data_bits
)  # Import individual functions from MatrixBuilder
import DataEncoding
from Format_String_Generator import *

Encoder = DataEncoding.Encoder()
ecc_engine = ErrorCorrectionEngine()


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
            "foreground_colour": "black",  # Renamed from foreground_color
            "background_colour": "white",  # Renamed from background_color
            "slideshow": False
        }

    def open_settings(self):
        dialog = SettingsDialog()
        # Set initial values in settings dialog based on current settings
        dialog.foreground_colour_input.setText(self.settings["foreground_colour"])  # Updated variable name
        dialog.background_colour_input.setText(self.settings["background_colour"])  # Updated variable name
        dialog.slideshow_checkbox.setChecked(self.settings["slideshow"])

        if dialog.exec_():
            self.settings = {
                "foreground_colour": dialog.foreground_colour_input.text(),  # Updated variable name
                "background_colour": dialog.background_colour_input.text(),  # Updated variable name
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
            foreground_colour_str=self.settings["foreground_colour"],  # Updated variable name
            background_colour_str=self.settings["background_colour"]  # Updated variable name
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
        working_matrix_step2, protected_areas_step2 = add_finder_pattern([row[:] for row in working_matrix], 0, 0,
                                                                         set(protected_areas))
        working_matrix_step2, protected_areas_step2 = add_finder_pattern(working_matrix_step2, 0, matrix_dimension - 7,
                                                                         protected_areas_step2)
        working_matrix_step2, protected_areas_step2 = add_finder_pattern(working_matrix_step2, matrix_dimension - 7, 0,
                                                                         protected_areas_step2)
        steps.append({"title": "Step 2: Finder Patterns", "matrix": working_matrix_step2})
        working_matrix = working_matrix_step2  # Update working_matrix
        protected_areas = protected_areas_step2  # Update protected_areas

        # Step 3: Add Separators
        # Capture protected areas *before* adding separators to identify *only* separators
        protected_areas_before_separators = set(protected_areas)
        working_matrix_step3, protected_areas_step3 = add_separators([row[:] for row in working_matrix],
                                                                     set(protected_areas))

        # Identify newly added separator cells
        separator_cells = protected_areas_step3 - protected_areas_before_separators
        highlight_map_step3 = {cell: 'blue' for cell in separator_cells}  # Highlight separators in blue
        steps.append({"title": "Step 3: Separators (Highlighted)", "matrix": working_matrix_step3,
                      "highlight_map": highlight_map_step3})
        working_matrix = working_matrix_step3
        protected_areas = protected_areas_step3

        # Step 4: Add Timing Patterns
        working_matrix_step4, protected_areas_step4 = add_timing_patterns([row[:] for row in working_matrix],
                                                                          set(protected_areas))
        steps.append({"title": "Step 4: Timing Patterns", "matrix": working_matrix_step4})
        working_matrix = working_matrix_step4
        protected_areas = protected_areas_step4

        # Step 5: Add Dark Module
        working_matrix_step5, protected_areas_step5 = add_dark_module([row[:] for row in working_matrix],
                                                                      current_version, set(protected_areas))
        steps.append({"title": "Step 5: Dark Module", "matrix": working_matrix_step5})
        working_matrix = working_matrix_step5
        protected_areas = protected_areas_step5

        # Step 6: Add Reserved Areas
        # Capture protected areas *before* adding reserved areas to identify *only* reserved areas
        protected_areas_before_reserved = set(protected_areas)
        working_matrix_step6, protected_areas_step6 = add_reserved_areas([row[:] for row in working_matrix],
                                                                         set(protected_areas))

        # Identify newly added reserved cells
        reserved_cells = protected_areas_step6 - protected_areas_before_reserved
        highlight_map_step6 = {cell: 'orange' for cell in reserved_cells}  # Highlight reserved areas in orange
        steps.append({"title": "Step 6: Reserved Areas (Highlighted)", "matrix": working_matrix_step6,
                      "highlight_map": highlight_map_step6})
        working_matrix = working_matrix_step6
        protected_areas = protected_areas_step6

        # Step 7: Add Alignment Pattern (if version >= 2)
        if current_version >= 2:
            working_matrix_step7, protected_areas_step7 = add_alignment_pattern([row[:] for row in working_matrix],
                                                                                set(protected_areas))
            steps.append({"title": "Step 7: Alignment Pattern", "matrix": working_matrix_step7})
            working_matrix = working_matrix_step7
            protected_areas = protected_areas_step7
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
            foreground_colour=self.settings["foreground_colour"],
            background_colour=self.settings["background_colour"]
        )
        overview_dialog.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FullQRApp()
    window.show()
    sys.exit(app.exec_())
