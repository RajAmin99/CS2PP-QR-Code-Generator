"""
MatrixBuilder.py

This module builds the QR code matrix based on the encoded data and error correction codewords.
"""

def print_matrix(matrix):
    for row in matrix:
        print(' '.join('█' if cell else ' ' if cell == 0 else '?' for cell in row))


def build_matrix(data_blocks):
    current_version = data_blocks['version']
    data_bytes = list(data_blocks['data'])
    full_codewords = bytearray(data_bytes + list(data_blocks['ecc_codewords']))
    binary_str = ''.join(format(b, '08b') for b in full_codewords)

    matrix_dimension = 21 + (current_version - 1) * 4
    matrix = [[None for _ in range(matrix_dimension)] for _ in range(matrix_dimension)]
    protected_areas = set()

    # Add structural elements
    matrix, protected_areas = add_finder_pattern(matrix, 0, 0, protected_areas)
    matrix, protected_areas = add_finder_pattern(matrix, 0, matrix_dimension - 7, protected_areas)
    matrix, protected_areas = add_finder_pattern(matrix, matrix_dimension - 7, 0, protected_areas)
    matrix, protected_areas = add_separators(matrix, protected_areas)
    matrix, protected_areas = add_timing_patterns(matrix, protected_areas)
    matrix, protected_areas = add_dark_module(matrix, current_version, protected_areas)
    matrix, protected_areas = add_reserved_areas(matrix, protected_areas)

    if current_version >= 2:
        matrix, protected_areas = add_alignment_pattern(matrix, protected_areas)

    matrix = add_data_bits(matrix, binary_str, protected_areas)
    return matrix, protected_areas


def add_finder_pattern(matrix, x, y, protected):
    """Add 7x7 finder pattern and update protected areas"""
    pattern = [
        [1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 1],
        [1, 0, 1, 1, 1, 0, 1],
        [1, 0, 1, 1, 1, 0, 1],
        [1, 0, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1]
    ]
    for i in range(7):
        for j in range(7):
            matrix[x + i][y + j] = pattern[i][j]
            protected.add((x + i, y + j))
    return matrix, protected


def add_separators(matrix, protected):
    """Add 1-module wide separators around finders"""
    size = len(matrix)
    # Horizontal separators
    for i in range(8):
        # Top-left
        matrix[7][i] = 0
        matrix[i][7] = 0
        # Top-right
        matrix[7][size - 1 - i] = 0
        matrix[size - 1 - i][7] = 0
        # Bottom-left
        matrix[size - 8 + i][7] = 0
        matrix[7][size - 8 + i] = 0
        protected.update({(7, i), (i, 7), (7, size - 1 - i), (size - 1 - i, 7), (size - 8 + i, 7), (7, size - 8 + i)})
    return matrix, protected


def add_alignment_pattern(matrix, protected):
    """Add version 2+ alignment pattern"""
    size = len(matrix)
    pattern = [
        [1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1],
        [1, 0, 1, 0, 1],
        [1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1]
    ]
    start = size - 9  # Center position for version 2
    for i in range(5):
        for j in range(5):
            matrix[start + i][start + j] = pattern[i][j]
            protected.add((start + i, start + j))
    return matrix, protected


def add_timing_patterns(matrix, protected):
    """Add timing patterns (alternating modules)"""
    size = len(matrix)
    # Horizontal timing pattern
    for col in range(8, size - 8):
        val = 0 if col % 2 else 1
        matrix[6][col] = val
        protected.add((6, col))

    # Vertical timing pattern
    for row in range(8, size - 8):
        val = 0 if row % 2 else 1
        matrix[row][6] = val
        protected.add((row, 6))
    return matrix, protected


def add_dark_module(matrix, version, protected):
    """Add mandatory dark module"""
    pos = 4 * version + 9
    matrix[pos][8] = 1
    protected.add((pos, 8))
    return matrix, protected


def add_reserved_areas(matrix, protected):
    """Reserve format/version info areas and initialize to 0"""
    size = len(matrix)
    # Format info around finders
    for i in range(9):
        positions = [
            (8, i), (i, 8),           # Top-left
            (8, size - 1 - i), (size - 1 - i, 8),  # Top-right
            (size - 8, i), (i, size - 8)  # Bottom-left
        ]
        for (row, col) in positions:
            if matrix[row][col] is None:  # Only initialize if not already set
                matrix[row][col] = 0
            protected.add((row, col))
    return matrix, protected

def add_data_bits(matrix, binary_str, protected):
    """Place data bits while respecting protected areas"""
    size = len(matrix)
    bit_index = 0
    direction = -1  # Start upward

    for right in range(size - 1, 0, -2):
        if right <= 6:
            right -= 1  # Skip vertical timing pattern

        for vertical in range(size):
            for col in (right, right - 1):
                row = size - 1 - vertical if direction == -1 else vertical

                if col < 0:  # Prevent negative column indices
                    continue

                if matrix[row][col] is None and (row, col) not in protected:
                    if bit_index < len(binary_str):
                        matrix[row][col] = int(binary_str[bit_index])
                        bit_index += 1
                    else:
                        matrix[row][col] = 0  # Padding

        direction *= -1  # Reverse direction

    # Fill any remaining None cells with 0
    for row in range(size):
        for col in range(size):
            if matrix[row][col] is None and (row, col) not in protected:
                matrix[row][col] = 0

    return matrix