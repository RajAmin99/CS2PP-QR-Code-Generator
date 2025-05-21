#! python3
# https://www.thonky.com/qr-code-tutorial/module-placement-matrix
# This is for import statements (from our individual code documents)
# import ...

# This is the main function/loop where everything final will be executed/handled
def main():
    pass


if __name__ == "__main__":
    main()
    """
    This function only runs if the file its in is being run, if a file is imported anywhere, this function doesnt run
    So that means you can use it in individual documents to test things, and when they're imported into the main file (this one)
    the function wont matter.
    """

def print_matrix(matrix):
    for row in matrix:
        print(row)

# Function to build matrix of bits list
def build_matrix(data_blocks):

    # check if data_blocks exceeds QR code V1 capacity (byte L encoding is 17)
    current_version = data_blocks['version']

    # set matrix size we expect: V1: 21x21 and V2: 25x25
    matrix_dimension = ((current_version-1)*4)+21
    matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]

    # set finder patterns
    matrix = add_pattern_finder(matrix,0,0) # top left
    matrix = add_pattern_finder(matrix,0,[(((current_version-1)*4)+21) - 7]) # bottom left
    matrix = add_pattern_finder(matrix,[(((current_version-1)*4)+21) - 7],0) # top right

    print(matrix)

    # add separators
    matrix = add_separators(matrix) # top left

    # add alignment pattern if required
    if current_version >= 2:
        matrix = add_alignment_pattern(matrix)

    # add timing patterns
    matrix = add_timing_patterns(matrix)

    # add dark module
    matrix[(4*current_version)+9][8] = 'D'

    # add reserved areas
    matrix = add_reserved_ares(matrix)

    print_matrix(matrix)

def add_pattern_finder(matrix, x_pos, y_pos):

    try:
        x_pos = x_pos.pop()
    except AttributeError:
        pass

    try:
        y_pos = y_pos.pop()
    except AttributeError:
        pass

    pattern_finder = [[1,1,1,1,1,1,1],[1,0,0,0,0,0,1],[1,0,1,1,1,0,1],[1,0,1,1,1,0,1],[1,0,1,1,1,0,1],[1,0,0,0,0,0,1],[1,1,1,1,1,1,1]]
    row_count = -1
    for row in pattern_finder:
        row_count = row_count + 1
        col_count = -1
        for col in row:
            col_count = col_count + 1
            matrix[int(x_pos)+int(row_count)][int(y_pos)+int(col_count)] = pattern_finder[row_count][col_count]
    return matrix

def add_separators(matrix):
    for i in range(9):
        # top left
        matrix[7][i-1] = 0
        matrix[i-1][7] = 0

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

    alignment_pattern = [[1,1,1,1,1],[1,0,0,0,1],[1,0,1,0,1],[1,0,0,0,1],[1,1,1,1,1]]

    row_count = -1
    for row in alignment_pattern:
        row_count = row_count + 1
        col_count = -1
        for col in row:
            col_count = col_count + 1
            matrix[len(matrix[0])-(5+col_count)][len(matrix[0])-(5+row_count)] = alignment_pattern[row_count][col_count]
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

def add_reserved_ares(matrix):

    for i in range(7):
        # top left
        matrix[8][i-1] = 'R'
        matrix[i-1][8] = 'R'
    matrix[7][8] = 'R'
    matrix[8][7] = 'R'
    matrix[8][8] = 'R'

    for i in range(8):
        # top right
        matrix[8][len(matrix[0]) - (i + 1)] = 'R'

    for i in range(7):
        # bottom left
        matrix[len(matrix[0]) - (i + 1)][8] = 'R'

    #Sif current_version >= 7:
        # reserva extra space

    return matrix

def add_data_bits(matrix):

    start_pos = [len(matrix)][len(matrix)]
    row = 0

    for row in (len(matrix)/2):
        first_bit = start_pos - row


    return matrix

testdata = {'data': {65, 134, 135, 71, 71, 7, 51, 162, 242, 119, 119, 114, 231, 54, 134, 247, 39, 71, 87, 38, 194, 230, 23, 66, 240, 236, 17, 236, 17, 236,17},
            'ecc_codewords': bytearray(b'\xe8;\xa7\xefq\xbc\xaf\x0e8^'),
            'version': 2, 'ecc_level': 'M', 'total_codewords': 441}
build_matrix(testdata)