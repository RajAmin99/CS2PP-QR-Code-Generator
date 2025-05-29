#!python3
"""
main.py
"""

import sys
from PyQt5.QtWidgets import QApplication, QMessageBox
from display import QRApp, matrix_to_qpixmap, QRCodeDialog
from ECC import ErrorCorrectionEngine
from MatrixBuilder import build_matrix
import DataEncoding
from Format_String_Generator import *


Encoder = DataEncoding.Encoder()
ecc_engine = ErrorCorrectionEngine()

class FullQRApp(QRApp):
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

        """
        # Assertions for debugging purposes
        data_bytes = Encoder.encode_data(text)
        print("data_bytes:", data_bytes, type(data_bytes))
        assert data_bytes is not None

        blocks = ecc_engine.generate_ecc(data_bytes)
        print("blocks:", blocks, type(blocks))
        assert blocks is not None

        matrix = build_matrix(blocks)
        print("matrix:", matrix, type(matrix))
        assert matrix is not None
        """

        try:
            # 1. turn your text (link) into a byte payload
            print(f"text: {text}\n\n")
            data_bytes = Encoder.encode_data(text)

            print(f"Data Bytes: {data_bytes}\n\n")


            # 2. attach ECC codewords
            blocks = ecc_engine.generate_ecc(data_bytes)

            print(f"Blocks: {blocks}\n\n")

            # 3. build the 2D matrix
            matrix, protected_areas = build_matrix(blocks)
            mask_result = ecc_engine.evaluate_masks(matrix, protected_areas)
            print(f"Mask Result: {mask_result}\n\n")
            print(f"Matrix: {matrix}\n\n")

            matrix = mask_result["masked_matrix"]
            print(f"Masked Matrix: {matrix}\n\n")

            generatorStr = format_str_generator(ecl=blocks["ecc_level"], maskNo=mask_result["best_mask"])
            addFormatStr(matrix, generatorStr)


            # 4. convert to a QPixmap and pop up the dialog
            pixmap = matrix_to_qpixmap(matrix, square_size=6)
            dialog = QRCodeDialog(pixmap)
            dialog.exec_()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            print(f"Error generating QR code: {e}")




if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FullQRApp()
    window.show()
    sys.exit(app.exec_())