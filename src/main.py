#! python3

def print_matrix(matrix):
    for row in matrix:
        print(row)

# Function to build matrix of bits list
def build_matrix(data_blocks):

    current_version = data_blocks['version']

    data_bytes = list(data_blocks['data'])
    #MENTION ABOUT SET IN DATA PARSED otherwise use: data_bytes.sorted(data_bytes)

    full_codewords = bytearray(data_bytes + list(data_blocks['ecc_codewords']))
    binary_str = ''.join(format(b, '08b') for b in full_codewords)

    # call function to create matrix
    matrix = create_matrix(current_version)

    # use function to set finder patterns
    matrix = set_finder_patterns(matrix, current_version)

    # add separators
    matrix = add_separators(matrix)

    # add alignment pattern if required
    if current_version >= 2:
        matrix = add_alignment_pattern(matrix)

    # add timing patterns
    matrix = add_timing_patterns(matrix)

    # add dark module
    matrix = add_dark_module(matrix, current_version)

    # add reserved areas
    matrix = add_reserved_areas(matrix)

    print_matrix(matrix)

    # add data
    matrix = add_data_bits(matrix, binary_str)

    print_matrix(matrix) # Printing class

def create_matrix(current_version):
    # set matrix size we expect: V1: 21x21 and V2: 25x25
    matrix_dimension = ((current_version-1)*4)+21
    matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
    return matrix

# Function to set the finder patterns
def set_finder_patterns(matrix, current_version):
    # set finder patterns
    matrix = add_pattern_finder(matrix, 0, 0)  # top left
    matrix = add_pattern_finder(matrix, 0, [(((current_version - 1) * 4) + 21) - 7])  # bottom left
    matrix = add_pattern_finder(matrix, [(((current_version - 1) * 4) + 21) - 7], 0)  # top right
    return matrix

# Function to add pattern finders
def add_pattern_finder(matrix, x_pos, y_pos):

    # check x position parsed is valid
    try:
        x_pos = x_pos.pop()
    except AttributeError:
        pass

    # check y position parsed is valid
    try:
        y_pos = y_pos.pop()
    except AttributeError:
        pass

    # define pattern finder arrangement
    pattern_finder = [[1,1,1,1,1,1,1],[1,0,0,0,0,0,1],[1,0,1,1,1,0,1],[1,0,1,1,1,0,1],[1,0,1,1,1,0,1],[1,0,0,0,0,0,1],[1,1,1,1,1,1,1]]
    # define row counter
    row_count = -1
    # loop through rows in pattern finder
    for row in pattern_finder:
        # increment row count
        row_count = row_count + 1
        # define column counter
        col_count = -1
        # loop through items in row
        for col in row:
            # increment col counter
            col_count = col_count + 1
            # set position in matrix to that in the pattern finder
            matrix[int(x_pos)+int(row_count)][int(y_pos)+int(col_count)] = int(pattern_finder[row_count][col_count])
    return matrix

# Functions to add separators
def add_separators(matrix):
    # loop through 9 positions
    for i in range(9):
        # set values in the top left to 0
        matrix[7][i-1] = 0
        matrix[i-1][7] = 0

    # loop through 8 positions
    for i in range(8):
        # set values in the top right to 0
        matrix[len(matrix[0]) - 8][i] = 0
        matrix[7][len(matrix[0]) - (i + 1)] = 0

        # set values in the bottom left to 0
        matrix[i][len(matrix[0]) - 8] = 0
        matrix[len(matrix[0]) - (i + 1)][7] = 0

    return matrix

# Function to add alignment patterns in specific patterns within the matrix
def add_alignment_pattern(matrix):

    # define the alignment pattern
    alignment_pattern = [[1,1,1,1,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,0,0,1],[1,1,1,1,1]]

    # add row counter
    row_count = -1
    # loop through alignment pattern
    for row in alignment_pattern:
        # increment row counter
        row_count = row_count + 1
        # define col counter
        col_count = -1
        # loop through items in the row
        for col in row:
            # increment col counter
            col_count = col_count + 1
            # set position in matrix to relevant position in alignment pattern
            matrix[len(matrix[0])-(5+row_count)][len(matrix[0])-(5+col_count)] = int(alignment_pattern[row_count][col_count])
    return matrix

# Function to add two lines of timing patterns at specific points
def add_timing_patterns(matrix):

    # define row counter
    row_count = -1
    # loop through matrix
    for row in matrix:
        # increment row counter
        row_count = row_count + 1
        # define col counter
        col_count = -1
        # loop through items in row
        for col in row:
            # increment col counter
            col_count = col_count + 1
            # check for row 6
            if row_count == 6:
                # check the value is of type None
                if col is None:
                    # if is an even column
                    if col_count % 2 == 0:
                        # set value to 1
                        matrix[6][col_count] = 1
                        # otherwise set value to 0
                    else:
                        matrix[6][col_count] = 0
            # check for column 6
            elif col_count == 6:
                # check the value is of type None
                if col is None:
                    # if is an even row
                    if row_count % 2 == 0:
                        # set value to 1
                        matrix[row_count][6] = 1
                    else:
                        # or set value to 0
                        matrix[row_count][6] = 0

    return matrix

# Function to add dark moducle
def add_dark_module(matrix, current_version):
    matrix[(4 * current_version) + 9][8] = 1
    return matrix

# Function to reserve areas in the matrix
def add_reserved_areas(matrix):

    # loop through 7 positions reserving spaces in the top left
    for i in range(7):
        # set to 0
        matrix[8][i-1] = 0
        matrix[i-1][8] = 0
    matrix[7][8] = 0
    matrix[8][7] = 0
    matrix[8][8] = 0

    # loop through 8 positions reserving space in the top right
    for i in range(8):
        # set to 0
        matrix[8][len(matrix[0]) - (i + 1)] = 0

    # loop through 7 positions reserving space in the bottom left
    for i in range(7):
        # set to 0
        matrix[len(matrix[0]) - (i + 1)][8] = 0

    return matrix

# Function to add the data bits into the blank matrix
def add_data_bits(matrix, binary_str):

    # define number of matrix rows
    matrix_rows = (len(matrix)-1)/2
    # define active column
    active_column = len(matrix) -1
    # define counter
    counter = -1

    # loop through matrix rows
    for i in range(int(matrix_rows)):
        # check if current col is 6
        if active_column == 6:
            # reduce active column (skip over 6)
            active_column = active_column - 1

        # if row in matrix is even
        if i % 2 == 0:
            # negative loop through first line in matrix
            for row in range(len(matrix)-1,-1,-1):
                # loop through columns in the first line
                for col in range(active_column,active_column-2,-1):
                    # check value in specific position is None
                    if matrix[row][col] == None:
                        # try to reduce error
                        try:
                            # increment counter
                            counter = counter + 1
                            # set matrix position to value in binary string
                            matrix[row][col] = int(binary_str[counter])
                        # if index error reduce counter back to previous set
                        except IndexError:
                            counter = counter - 1
            # reduce active column
            active_column = active_column - 2
        # otherwise if row is odd
        else:
            # loop through row in matrix
            for row in range(len(matrix)):
                # loop through columns in matrix
                for col in range(active_column, active_column-2,-1):
                    # check value at position is None
                    if matrix[row][col] == None:
                        # try to reduce error
                        try:
                            # increment counter
                            counter = counter + 1
                            # set position in matrix to relevant position in binary string
                            matrix[row][col] = int(binary_str[counter])
                        except IndexError:
                            # reduce column to prior value
                            counter = counter - 1
            # decrease the active column
            active_column = active_column - 2

    return matrix

# Function which returns an empty matrix with only the required patterns and reserved areas
def create_matrix_of_patterns(current_version):

    # create empty matrix
    matrix_dimension = ((current_version - 1) * 4) + 21
    matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]

    # use function to set finder patterns
    matrix = set_finder_patterns(matrix, current_version)

    # add separators
    matrix = add_separators(matrix)

    # add alignment pattern if required
    if current_version >= 2:
        matrix = add_alignment_pattern(matrix)

    # add timing patterns
    matrix = add_timing_patterns(matrix)

    # add dark module
    matrix = add_dark_module(matrix, current_version)

    # add reserved areas
    matrix = add_reserved_areas(matrix)

    return matrix

testdata = {'data': [65, 134, 135, 71, 71, 7, 51, 162, 242, 119, 119, 114, 231, 54, 134, 247, 39, 71, 87, 38, 194, 230, 23, 66, 240, 236, 17, 236, 17, 236, 17],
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