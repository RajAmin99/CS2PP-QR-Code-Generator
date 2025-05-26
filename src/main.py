#! python3

# This is for import statements (from our individual code documents)
import DataEncoding
import ECC
import display as gui
import sys

# This is for the GUI import, which will be used to display the QR code
def GUI():
    app = gui.QApplication(sys.argv)
    window = gui.QRApp()
    window.show()
    sys.exit(app.exec_())

# This is the main function/loop where everything final will be executed/handled
def main():

    # Importing the necessary classes from the modules
    Encoder = DataEncoding.Encoder()
    ErrorCorrectionEngine = ECC.ErrorCorrectionEngine()


    def print_matrix(matrix):
        for row in matrix:
            print(row)

    # Function to build matrix of bits list
    def build_matrix(data_blocks):

        # check if data_blocks exceeds QR code V1 capacity (byte L encoding is 17)
        current_version = data_blocks['version']

        data_bytes = list(data_blocks['data'])
        # MENTION ABOUT SET IN DATA PARSED otherwise use: data_bytes.sorted(data_bytes)

        full_codewords = bytearray(data_bytes + list(data_blocks['ecc_codewords']))
        binary_str = ''.join(format(b, '08b') for b in full_codewords)

        # set matrix size we expect: V1: 21x21 and V2: 25x25
        matrix_dimension = ((current_version - 1) * 4) + 21
        matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]

        # set finder patterns
        matrix = add_pattern_finder(matrix, 0, 0)  # top left
        matrix = add_pattern_finder(matrix, 0, [(((current_version - 1) * 4) + 21) - 7])  # bottom left
        matrix = add_pattern_finder(matrix, [(((current_version - 1) * 4) + 21) - 7], 0)  # top right

        # add separators
        matrix = add_separators(matrix)  # top left

        # add alignment pattern if required
        if current_version >= 2:
            matrix = add_alignment_pattern(matrix)

        # add timing patterns
        matrix = add_timing_patterns(matrix)

        # add dark module
        matrix[(4 * current_version) + 9][8] = 1

        # add reserved areas
        matrix = add_reserved_areas(matrix)

        # add data
        matrix = add_data_bits(matrix, binary_str)

        print_matrix(matrix)
        print(binary_str)

    def add_pattern_finder(matrix, x_pos, y_pos):

        try:
            x_pos = x_pos.pop()
        except AttributeError:
            pass

        try:
            y_pos = y_pos.pop()
        except AttributeError:
            pass

        pattern_finder = [[1, 1, 1, 1, 1, 1, 1], [1, 0, 0, 0, 0, 0, 1], [1, 0, 1, 1, 1, 0, 1], [1, 0, 1, 1, 1, 0, 1],
                          [1, 0, 1, 1, 1, 0, 1], [1, 0, 0, 0, 0, 0, 1], [1, 1, 1, 1, 1, 1, 1]]
        row_count = -1
        for row in pattern_finder:
            row_count = row_count + 1
            col_count = -1
            for col in row:
                col_count = col_count + 1
                matrix[int(x_pos) + int(row_count)][int(y_pos) + int(col_count)] = int(
                    pattern_finder[row_count][col_count])
        return matrix

    def add_separators(matrix):
        for i in range(9):
            # top left
            matrix[7][i - 1] = 0
            matrix[i - 1][7] = 0

        for i in range(8):
            # top right
            matrix[len(matrix[0]) - 8][i] = 0
            matrix[7][len(matrix[0]) - (i + 1)] = 0

            # bottom left
            matrix[i][len(matrix[0]) - 8] = 0
            matrix[len(matrix[0]) - (i + 1)][7] = 0

        return matrix

    def add_alignment_pattern(matrix):

        # potench modify for higher versions using pattern table

        alignment_pattern = [[1, 1, 1, 1, 1], [1, 0, 0, 0, 1], [1, 0, 1, 0, 1], [1, 0, 0, 0, 1], [1, 1, 1, 1, 1]]

        row_count = -1
        for row in alignment_pattern:
            row_count = row_count + 1
            col_count = -1
            for col in row:
                col_count = col_count + 1
                matrix[len(matrix[0]) - (5 + row_count)][len(matrix[0]) - (5 + col_count)] = int(
                    alignment_pattern[row_count][col_count])
        return matrix

    def add_timing_patterns(matrix):

        row_count = -1
        for row in matrix:
            row_count = row_count + 1
            col_count = -1
            for col in row:
                col_count = col_count + 1
                if row_count == 6:
                    if col is None:
                        if col_count % 2 == 0:
                            matrix[6][col_count] = 1
                        else:
                            matrix[6][col_count] = 0
                elif col_count == 6:
                    if col is None:
                        if row_count % 2 == 0:
                            matrix[row_count][6] = 1
                        else:
                            matrix[row_count][6] = 0

        return matrix

    def add_reserved_areas(matrix):

        for i in range(7):
            # top left
            matrix[8][i - 1] = 0
            matrix[i - 1][8] = 0
        matrix[7][8] = 0
        matrix[8][7] = 0
        matrix[8][8] = 0

        for i in range(8):
            # top right
            matrix[8][len(matrix[0]) - (i + 1)] = 0

        for i in range(7):
            # bottom left
            matrix[len(matrix[0]) - (i + 1)][8] = 0

        return matrix

    def add_data_bits(matrix, binary_str):

        matrix_rows = (len(matrix) - 1) / 2
        active_column = len(matrix) - 1
        counter = -1

        for i in range(int(matrix_rows)):
            if active_column == 6:
                active_column = active_column - 1

            if i % 2 == 0:
                for row in range(len(matrix) - 1, -1, -1):
                    for col in range(active_column, active_column - 2, -1):
                        if matrix[row][col] == None:
                            try:
                                counter = counter + 1
                                matrix[row][col] = int(binary_str[counter])
                            except IndexError:
                                pass
                active_column = active_column - 2
            else:
                for row in range(len(matrix)):
                    for col in range(active_column, active_column - 2, -1):
                        if matrix[row][col] == None:
                            try:
                                counter = counter + 1
                                matrix[row][col] = int(binary_str[counter])
                            except IndexError:
                                pass
                active_column = active_column - 2

        return matrix

    testdata = {
        'data': [65, 134, 135, 71, 71, 7, 51, 162, 242, 119, 119, 114, 231, 54, 134, 247, 39, 71, 87, 38, 194, 230, 23,
                 66, 240, 236, 17, 236, 17, 236, 17],
        'ecc_codewords': bytearray(b'\xe8;\xa7\xefq\xbc\xaf\x0e8^'),
        'version': 2, 'ecc_level': 'M', 'total_codewords': 441}
    testdata2 = {
        'data': [
            0x40, 0x51, 0x52, 0x53, 0x54, 0x20, 0x51, 0x52, 0x53, 0x54,
            0x41, 0x42, 0x43, 0x44, 0x45, 0x46, 0x30, 0x31, 0x32, 0x33,
            0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x61, 0x62, 0x63, 0x64,
            0x65, 0x66, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28,
            0x29, 0x2A, 0x2B, 0x2C
        ],
        'ecc_codewords': bytearray([
            0x79, 0xC5, 0x3A, 0x2B, 0x61, 0x14, 0x56, 0x6F, 0x4B, 0x34,
            0xB0, 0x93, 0xD0, 0xE2, 0x11, 0xA4, 0x8C, 0x8D
        ]),
        'version': 2,
        'ecc_level': 'M',
        'total_codewords': 44 + 18  # 62 codewords
    }
    build_matrix(testdata2)

    # import display module and run GUI, things still need to be returned TO the GUI to display things
    GUI()


if __name__ == "__main__":
    main()
