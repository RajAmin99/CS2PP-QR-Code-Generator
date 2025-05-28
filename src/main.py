# Updated File: main.py
# Reason: Re-adding ecc_combo and settings features to FullQRApp.__init__

# !python3

import sys
from PyQt5.QtWidgets import (
    QApplication, QMessageBox, QLabel, QComboBox, QPushButton, QHBoxLayout  # Other widgets imported from display
)
# Import display-related classes and functions from display.py
from display import QRApp, QRCodeDialog, SettingsDialog, SlideshowOverviewDialog, matrix_to_colored_qpixmap
from ECC import ErrorCorrectionEngine
from MatrixBuilder import (
    build_matrix, add_finder_pattern, add_separators, add_timing_patterns,
    add_dark_module, add_reserved_areas, add_alignment_pattern, add_data_bits
)
import DataEncoding
from Format_String_Generator import format_str_generator, addFormatStr

Encoder = DataEncoding.Encoder()
ecc_engine = ErrorCorrectionEngine()


class FullQRApp(QRApp):
    def __init__(self):
        super().__init__()
        self.setGeometry(100, 100, 800, 600)

        # Add ECC level selection
        self.ecc_label = QLabel("ECC Level:")
        self.ecc_combo = QComboBox()
        self.ecc_combo.addItems(["L", "M"])  # Low and Medium ECC levels

        ecc_layout = QHBoxLayout()
        ecc_layout.addWidget(self.ecc_label)
        ecc_layout.addWidget(self.ecc_combo)
        # Insert ECC selection UI elements into the layout.
        # Original QRApp layout: entry (0), warning_label (1), create_button (2), exit_button (3)
        # Inserting ecc_layout at index 1, after the entry field.
        self.layout.insertLayout(1, ecc_layout)

        # Settings button and functionality
        self.settings_button = QPushButton("Settings")
        self.settings_button.clicked.connect(self.open_settings)
        # Insert settings_button. After ecc_layout at index 1, warning_label is at 2.
        # So, insert settings_button at index 3, before the original create_button.
        self.layout.insertWidget(3, self.settings_button)

        self.settings = {
            "foreground_colour": "black",
            "background_colour": "white",
            "slideshow": False
        }

    def open_settings(self):
        dialog = SettingsDialog()
        dialog.foreground_colour_input.setText(self.settings["foreground_colour"])
        dialog.background_colour_input.setText(self.settings["background_colour"])
        dialog.slideshow_checkbox.setChecked(self.settings["slideshow"])

        if dialog.exec_():
            self.settings["foreground_colour"] = dialog.foreground_colour_input.text()
            self.settings["background_colour"] = dialog.background_colour_input.text()
            self.settings["slideshow"] = dialog.slideshow_checkbox.isChecked()

    def generate_qr_code(self):
        text = self.entry.text()
        if not text:
            QMessageBox.warning(self, "Warning", "Entry is empty!")
            return

        reply = QMessageBox.question(
            self, "Security Warning",
            "QR codes can lead to malicious links.\nGenerate and view this code?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        try:
            data_codewords = Encoder.encode_data(text)
            current_version = Encoder.version

            # This line caused the error, should now work as self.ecc_combo is initialized
            selected_ecc_level = self.ecc_combo.currentText()

            if current_version in ecc_engine.ecc_config:
                ecc_engine.ecc_config[current_version]["ecc_level"] = selected_ecc_level
            else:
                raise ValueError(f"ECC config not found for version {current_version}")

            ecc_blocks = ecc_engine.generate_ecc(bytearray(data_codewords))
            matrix_before_masking, protected_areas_from_build = build_matrix(ecc_blocks)

            mask_result = ecc_engine.evaluate_masks(
                [row[:] for row in matrix_before_masking],
                protected_areas_from_build
            )
            masked_matrix = mask_result["masked_matrix"]
            best_mask_pattern_id = mask_result["best_mask"]

            final_format_string = format_str_generator(
                ecl=ecc_blocks["ecc_level"],
                maskNo=best_mask_pattern_id
            )

            final_qr_matrix = addFormatStr(
                [row[:] for row in masked_matrix],
                final_format_string
            )

            if self.settings["slideshow"]:
                self.show_matrix_slideshow_overview(
                    text_data=text,
                    version=current_version,
                    ecc_level=ecc_blocks["ecc_level"],
                    initial_matrix_elements=protected_areas_from_build,
                    unmasked_data_matrix=matrix_before_masking,
                    best_mask_id=best_mask_pattern_id,
                    protected_areas_for_masking=protected_areas_from_build,
                    format_string_to_apply=final_format_string,
                    fully_generated_qr_matrix=final_qr_matrix
                )
            else:
                self.show_qr(final_qr_matrix)

        except ValueError as ve:
            QMessageBox.critical(self, "Input Error", str(ve))
            print(f"Error generating QR code (ValueError): {ve}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")
            import traceback
            print(f"Error generating QR code: {e}\n{traceback.format_exc()}")

    def show_qr(self, matrix):
        pixmap = matrix_to_colored_qpixmap(
            matrix, square_size=6,
            foreground_colour_str=self.settings["foreground_colour"],
            background_colour_str=self.settings["background_colour"]
        )
        dialog = QRCodeDialog(pixmap)
        dialog.exec_()

    def show_matrix_slideshow_overview(self, text_data, version, ecc_level,
                                       initial_matrix_elements,
                                       unmasked_data_matrix,
                                       best_mask_id,
                                       protected_areas_for_masking,
                                       format_string_to_apply,
                                       fully_generated_qr_matrix):
        steps = []
        matrix_dimension = 21 + (version - 1) * 4

        empty_matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
        steps.append({"title": "Step 1: Empty Matrix", "matrix": [row[:] for row in empty_matrix]})

        current_matrix_for_slideshow = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
        temp_protected = set()

        current_matrix_for_slideshow, temp_protected = add_finder_pattern(current_matrix_for_slideshow, 0, 0,
                                                                          temp_protected)
        current_matrix_for_slideshow, temp_protected = add_finder_pattern(current_matrix_for_slideshow, 0,
                                                                          matrix_dimension - 7, temp_protected)
        current_matrix_for_slideshow, temp_protected = add_finder_pattern(current_matrix_for_slideshow,
                                                                          matrix_dimension - 7, 0, temp_protected)
        steps.append({"title": "Step 2: Finder Patterns", "matrix": [row[:] for row in current_matrix_for_slideshow]})

        protected_before_sep = set(temp_protected)
        current_matrix_for_slideshow, temp_protected = add_separators(current_matrix_for_slideshow, temp_protected)
        separator_cells = temp_protected - protected_before_sep
        highlight_map_sep = {cell: 'blue' for cell in separator_cells}
        steps.append(
            {"title": "Step 3: Separators (Highlighted)", "matrix": [row[:] for row in current_matrix_for_slideshow],
             "highlight_map": highlight_map_sep})

        current_matrix_for_slideshow, temp_protected = add_timing_patterns(current_matrix_for_slideshow, temp_protected)
        steps.append({"title": "Step 4: Timing Patterns", "matrix": [row[:] for row in current_matrix_for_slideshow]})

        current_matrix_for_slideshow, temp_protected = add_dark_module(current_matrix_for_slideshow, version,
                                                                       temp_protected)
        steps.append({"title": "Step 5: Dark Module", "matrix": [row[:] for row in current_matrix_for_slideshow]})

        protected_before_reserved = set(temp_protected)
        current_matrix_for_slideshow, temp_protected = add_reserved_areas(current_matrix_for_slideshow, version,
                                                                          temp_protected)
        reserved_cells = temp_protected - protected_before_reserved
        highlight_map_reserved = {cell: 'orange' for cell in reserved_cells}
        steps.append({"title": "Step 6: Reserved Areas (Format/Version - Highlighted)",
                      "matrix": [row[:] for row in current_matrix_for_slideshow],
                      "highlight_map": highlight_map_reserved})

        if version >= 2:
            current_matrix_for_slideshow, temp_protected = add_alignment_pattern(current_matrix_for_slideshow,
                                                                                 temp_protected)
            steps.append(
                {"title": "Step 7: Alignment Pattern", "matrix": [row[:] for row in current_matrix_for_slideshow]})
        else:
            steps.append({"title": "Step 7: (No Alignment Pattern for V1)",
                          "matrix": [row[:] for row in current_matrix_for_slideshow]})

        steps.append(
            {"title": "Step 8: Data & ECC Bits (Unmasked)", "matrix": [row[:] for row in unmasked_data_matrix]})

        masked_matrix_for_slideshow = ecc_engine._apply_mask_pattern(
            [row[:] for row in unmasked_data_matrix],
            best_mask_id,
            protected_areas_for_masking
        )
        steps.append({"title": f"Step 9: Mask Pattern {best_mask_id} Applied",
                      "matrix": [row[:] for row in masked_matrix_for_slideshow]})

        steps.append({"title": "Step 10: Format String Added", "matrix": [row[:] for row in fully_generated_qr_matrix]})

        overview_dialog = SlideshowOverviewDialog(
            steps, fully_generated_qr_matrix,
            foreground_colour=self.settings["foreground_colour"],
            background_colour=self.settings["background_colour"]
        )
        overview_dialog.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    #from PyQt5.QtGui import QPainter

    window = FullQRApp()
    window.show()
    sys.exit(app.exec_())