# Updated File: MatrixBuilder.py
# Reason: Correcting add_separators logic and ensuring protected set is handled consistently.

"""
MatrixBuilder.py

This module builds the QR code matrix based on the encoded data and error correction codewords.
"""

def print_matrix(matrix):
    for row in matrix:
        print(' '.join(str(cell) if cell is not None else '?' for cell in row))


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

    matrix, protected_areas = add_separators(matrix, protected_areas) # Corrected separators

    matrix, protected_areas = add_timing_patterns(matrix, protected_areas)
    matrix, protected_areas = add_dark_module(matrix, current_version, protected_areas)

    # Reserve areas for format information (these are protected from data bits and masking)
    # The actual format bits are written later by addFormatStr AFTER masking.
    matrix, protected_areas = add_reserved_areas(matrix, current_version, protected_areas)


    if current_version >= 2:
        matrix, protected_areas = add_alignment_pattern(matrix, protected_areas)

    # Data bits are placed respecting protected areas. They will be masked later.
    matrix = add_data_bits(matrix, binary_str, protected_areas)

    # The matrix returned here has patterns and unmasked data.
    # Masking and Format String application happen in main.py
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

    # Top-left finder (coords 0,0 to 6,6)
    for i in range(8): # 0 to 7
        # Horizontal separator below top-left finder
        if 0 <= i < 8: #col 0 to 7
            matrix[7][i] = 0
            protected.add((7, i))
        # Vertical separator right of top-left finder
        if 0 <= i < 8: #row 0 to 7
            matrix[i][7] = 0
            protected.add((i, 7))

    # Top-right finder (coords 0,size-7 to 6,size-1)
    for i in range(8): # 0 to 7
        # Horizontal separator below top-right finder
        # Spans columns from size-8 to size-1, at row 7
        if 0 <= i < 8:
             matrix[7][size - 8 + i] = 0
             protected.add((7, size - 8 + i))
        # Vertical separator left of top-right finder
        # Spans rows from 0 to 7, at column size-8
        if 0 <= i < 8:
            matrix[i][size - 8] = 0
            protected.add((i, size - 8))

    # Bottom-left finder (coords size-7,0 to size-1,6)
    for i in range(8): # 0 to 7
        # Horizontal separator above bottom-left finder
        # Spans columns from 0 to 7, at row size-8
        if 0 <= i < 8:
            matrix[size - 8][i] = 0
            protected.add((size - 8, i))
        # Vertical separator right of bottom-left finder
        # Spans rows from size-8 to size-1, at column 7
        if 0 <= i < 8:
            matrix[size - 8 + i][7] = 0
            protected.add((size - 8 + i, 7))

    return matrix, protected


def add_alignment_pattern(matrix, protected):
    """Add version 2+ alignment pattern"""
    size = len(matrix)
    # For V2 (25x25), alignment pattern center is (18,18). Pattern is 5x5.
    # Coordinates are (16,16) to (20,20)
    # This corresponds to size-9 for V2, as size-9 = 25-9=16
    # In general, for other versions, positions are table based.
    # For V2, it's fixed at one position.
    # The spec gives positions relative to corners or other points.
    # For V2, the only alignment pattern is at (size-7-2, size-7-2) -> (18,18) center.
    # The top-left of this 5x5 pattern is (18-2, 18-2) = (16,16).
    # So, start = size - 9 works for V2.

    pattern_coords = [] # Will be defined based on version if more versions supported
    if size == 25: # Version 2
        pattern_coords.append(size - 9) # Top-left of the pattern (16)

    pattern = [
        [1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1],
        [1, 0, 1, 0, 1],
        [1, 0, 0, 0, 1],
        [1, 1, 1, 1, 1]
    ]

    if pattern_coords: # Only V2 implemented here
        coord = pattern_coords[0] # For V2, there's one: (16,16)
        for r_offset in range(5):
            for c_offset in range(5):
                row, col = coord + r_offset, coord + c_offset
                matrix[row][col] = pattern[r_offset][c_offset]
                protected.add((row, col))
    return matrix, protected


def add_timing_patterns(matrix, protected):
    """Add timing patterns (alternating modules)"""
    size = len(matrix)
    # Horizontal timing pattern (row 6, between separators)
    for col in range(8, size - 8): # From col 8 up to (but not including) col size-8
        val = 1 if (col - 8) % 2 == 0 else 0 # Start with 1
        matrix[6][col] = val
        protected.add((6, col))

    # Vertical timing pattern (col 6, between separators)
    for row in range(8, size - 8): # From row 8 up to (but not including) row size-8
        val = 1 if (row - 8) % 2 == 0 else 0 # Start with 1
        matrix[row][6] = val
        protected.add((row, 6))
    return matrix, protected


def add_dark_module(matrix, version, protected):
    """Add mandatory dark module"""
    # Position: (4*V + 9, 8)
    # For V1 (size 21): (13,8)
    # For V2 (size 25): (17,8)
    row_pos = 4 * version + 9
    col_pos = 8
    matrix[row_pos][col_pos] = 1
    protected.add((row_pos, col_pos))
    return matrix, protected


def add_reserved_areas(matrix, version, protected_input):
    """Reserve format/version info areas and initialize to a placeholder (e.g. 0 or None).
    Actual bits are set by addFormatStr (and addVersionStr for V7+).
    These areas must be protected from data bit placement and masking.
    """
    size = len(matrix)
    # Using a copy of the protected set to avoid modifying it if passed from elsewhere unexpectedly
    protected = set(protected_input)

    # Format Information areas (15 bits each, 2 copies)
    # Primary copy locations
    for c in range(9): # cols 0-8
        if c != 6: # Skip timing pattern at (8,6)
            protected.add((8, c))
            if matrix[8][c] is None: matrix[8][c] = 0 # Placeholder
    for r in range(9): # rows 0-8
        if r != 6: # Skip timing pattern at (6,8)
            protected.add((r, 8))
            if matrix[r][8] is None: matrix[r][8] = 0 # Placeholder

    # Copied locations
    # Vertical strip near bottom-left finder
    for r_idx in range(8): # Corresponds to FS0-FS7 normally from N-1 down to N-8
        protected.add((size - 1 - r_idx, 8))
        if matrix[size - 1 - r_idx][8] is None: matrix[size - 1 - r_idx][8] = 0

    # Horizontal strip near top-right finder
    for c_idx in range(8): # Corresponds to FS8-FS14 normally from N-8 over to N-1
        protected.add((8, size - 1 - c_idx))
        if matrix[8][size - 1 - c_idx] is None: matrix[8][size - 1 - c_idx] = 0

    # For Version Information (V7+) - not implemented here, but these areas would also be protected.
    if version >= 7:
        # Top-right version block: 6x3 area
        for r_offset in range(6):
            for c_offset in range(3):
                protected.add((r_offset, size - 11 + c_offset))
                if matrix[r_offset][size - 11 + c_offset] is None: matrix[r_offset][size - 11 + c_offset] = 0
        # Bottom-left version block: 3x6 area
        for r_offset in range(3):
            for c_offset in range(6):
                protected.add((size - 11 + r_offset, c_offset))
                if matrix[size - 11 + r_offset][c_offset] is None: matrix[size - 11 + r_offset][c_offset] = 0

    return matrix, protected

def add_data_bits(matrix, binary_str, protected):
    """Place data bits while respecting protected areas"""
    size = len(matrix)
    bit_index = 0
    direction = -1  # Start upward: -1 means up, 1 means down

    # Iterate columns from right to left, two at a time (for the two columns of a zig-zag pass)
    for c_base in range(size - 1, 0, -2): # rightmost column index of the pair
        col_pair_right = c_base
        col_pair_left = c_base - 1

        if col_pair_right == 6: # Skip vertical timing pattern area by shifting left
            col_pair_right -=1
            col_pair_left -=1
        elif col_pair_left == 6: # If left column of pair is timing, just use right (should be caught by above)
             # This case might mean c_base was 7, so pair is (7,6), skip 6.
             # This is tricky. Simpler: if current col is 6, continue to next col in pair iteration.
             pass


        for v_scan in range(size): # Iterates through rows essentially (0 to size-1)
            row = (size - 1 - v_scan) if direction == -1 else v_scan # Determine current row based on direction

            # Place bit in right column of the pair
            if col_pair_right >=0: # ensure column is valid
                if matrix[row][col_pair_right] is None and (row, col_pair_right) not in protected:
                    if bit_index < len(binary_str):
                        matrix[row][col_pair_right] = int(binary_str[bit_index])
                        bit_index += 1
                    else: # Should have enough bits from encoding to fill all data modules
                        matrix[row][col_pair_right] = 0 # Default padding if data runs short (should not happen with proper encoding)

            # Place bit in left column of the pair
            if col_pair_left >=0: # ensure column is valid
                if matrix[row][col_pair_left] is None and (row, col_pair_left) not in protected:
                    if bit_index < len(binary_str):
                        matrix[row][col_pair_left] = int(binary_str[bit_index])
                        bit_index += 1
                    else:
                        matrix[row][col_pair_left] = 0

        direction *= -1  # Reverse direction for the next pair of columns

    # Fill any remaining None cells (that are not protected) with 0.
    # This should ideally not happen if the number of data bits + ECC bits matches module capacity.
    for r in range(size):
        for c in range(size):
            if matrix[r][c] is None and (r, c) not in protected:
                matrix[r][c] = 0
    return matrix