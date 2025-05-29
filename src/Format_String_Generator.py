def print_matrix(matrix):
    for row in matrix:
        print(row)

# Function to generate the format string to fill the reserve areas
# parse the error correction level and mask number
def format_str_generator(ecl, maskNo):

    # determine error correction level bits from the error correction level
    if ecl == "L":
        eclBits = "01"
    elif ecl == "M":
        eclBits = "00"
    elif ecl == "Q":
        eclBits = "11"
    elif ecl == "H":
        eclBits = "10"
    else:
        # raise error for invalid inputs
        raise ValueError("Invalid error correction level.")

    # determine 3 binary digits from the mask number
    maskBits = bin(maskNo)[2:].zfill(3)

    # append binary strings
    fiveBitStr = eclBits + maskBits

    # Get list of integers
    fifteenBitStr = [int(b) for b in fiveBitStr + "0000000000"]
    generatorPolynomial = [int(b) for b in "10100110111"]

    # Loop through binary string and XOR operation 
    for i in range(len(fiveBitStr)):
        if fifteenBitStr[i] == 1:
            for j in range(len(generatorPolynomial)):
                fifteenBitStr[i + j] ^= generatorPolynomial[j]

    # Get remainder bits
    remainder = fifteenBitStr[-10:]
    raw_result = [int(b) for b in fiveBitStr] + remainder

    # Format mask
    format_mask_bits = [int(b) for b in "101010000010010"]
    final_result_bits = [raw_result[i] ^ format_mask_bits[i] for i in range(15)]

    return ''.join(map(str, final_result_bits))

# Function to apply the format string into the matrix
# parse a matrix and the format string
def addFormatStr(matrix, formatString):
    N = len(matrix)
    fs_bits = [int(b) for b in formatString]

    # Standard positions for the 15 format bits
    # Primary group (around top-left finder and along top/left edges)
    primary_coords = [
        (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
        (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)
    ]

    # Copied group (mirrored positions)
    copied_coords = [
        (N - 1, 8), (N - 2, 8), (N - 3, 8), (N - 4, 8), (N - 5, 8), (N - 6, 8), (N - 7, 8),
        (N - 8, 8),  # This is a copy of 7
        (8, N - 7), (8, N - 6), (8, N - 5), (8, N - 4), (8, N - 3), (8, N - 2), (8, N - 1) 
    ]

    # Corrected standard copied_coords mapping directly to fs_bits index:
    copied_coords_final = [
        (N - 1, 8), (N - 2, 8), (N - 3, 8), (N - 4, 8), (N - 5, 8), (N - 6, 8), (N - 7, 8), 
        (N - 8, 8),  # FS[7]
        (8, N - 7), (8, N - 6), (8, N - 5), (8, N - 4), (8, N - 3), (8, N - 2), (8, N - 1) 
    ]

    for i in range(15):
        bit_to_place = fs_bits[i]

        # Place in primary position
        r1, c1 = primary_coords[i]
        matrix[r1][c1] = bit_to_place

        # Place in copied position
        r2, c2 = copied_coords_final[i]
        matrix[r2][c2] = bit_to_place

    return matrix


# Example usage (remains for testing if run directly)
if __name__ == "__main__":
    matrix_v1_empty = [[None for _ in range(21)] for _ in range(21)]
    matrix_v2_empty = [[None for _ in range(25)] for _ in range(25)]

    # Test V1
    print("Test V1 (L, Mask 0)")
    fs_v1 = format_str_generator(ecl="L", maskNo=0)  # Example
    print("V1 Format String:", fs_v1)
    matrix_v1_with_fs = addFormatStr(matrix_v1_empty, fs_v1)
    # print_matrix(matrix_v1_with_fs)

    # Test V2
    print("\nTest V2 (M, Mask 4)")
    fs_v2 = format_str_generator(ecl="M", maskNo=4)
    print("V2 Format String:", fs_v2)
    matrix_v2_with_fs = addFormatStr(matrix_v2_empty, fs_v2)
    # print_matrix(matrix_v2_with_fs)