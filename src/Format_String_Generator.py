# Updated File: Format_String_Generator.py
# Reason: Rewriting addFormatStr for accurate placement of format bits.

def print_matrix(matrix):
    for row in matrix:
        print(row)


def format_str_generator(ecl, maskNo):
    if ecl == "L":
        eclBits = "01"
    elif ecl == "M":
        eclBits = "00"
    elif ecl == "Q":
        eclBits = "11"
    elif ecl == "H":
        eclBits = "10"
    else:
        raise ValueError("Invalid error correction level.")

    maskBits = bin(maskNo)[2:].zfill(3)
    fiveBitStr = eclBits + maskBits
    # Convert to list of integers
    fifteenBitStr = [int(b) for b in fiveBitStr + "0000000000"]
    generatorPolynomial = [int(b) for b in "10100110111"]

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
        (N - 8, 8),  # This is FS[7] copy
        (8, N - 7), (8, N - 6), (8, N - 5), (8, N - 4), (8, N - 3), (8, N - 2), (8, N - 1)  # FS[8] to FS[14] copies
    ]

    # Quick check for standard placement diagram for FS[7] and FS[8] copy.
    # FS[7] copy is (N-8,8). This is standard.
    # FS[8] copy is (8,N-7). This is standard.

    # Re-align copied_coords based on FS bit index
    # FS[0] to FS[6] vertical at bottom left area
    # FS[7] corner bit
    # FS[8] to FS[14] horizontal at top right area

    # Corrected standard copied_coords mapping directly to fs_bits index:
    # FS[0] -> (N-1,8) ... FS[6] -> (N-7,8)
    # FS[7] -> (N-8,8)
    # FS[8] -> (8,N-7) ... FS[14] -> (8,N-1)

    copied_coords_final = [
        (N - 1, 8), (N - 2, 8), (N - 3, 8), (N - 4, 8), (N - 5, 8), (N - 6, 8), (N - 7, 8),  # FS[0] - FS[6]
        (N - 8, 8),  # FS[7]
        (8, N - 7), (8, N - 6), (8, N - 5), (8, N - 4), (8, N - 3), (8, N - 2), (8, N - 1)  # FS[8] - FS[14]
    ]

    for i in range(15):
        bit_to_place = fs_bits[i]

        # Place in primary position
        r1, c1 = primary_coords[i]
        matrix[r1][c1] = bit_to_place

        # Place in copied position
        r2, c2 = copied_coords_final[i]
        matrix[r2][c2] = bit_to_place

    # The dark module at (8, N-8) for Version 7+ is for Version Info, not Format Info.
    # For V1/V2, format info is placed as above.
    # There is also a fixed '1' bit for format information area at (8,N-8) for V1-6 if Version info is not used.
    # This is often referred to as the "dark module" of format information.
    # However, the format_str_generator already XORs with the mask "101010000010010",
    # and the primary_coords[7] is (8,8), copied_coords_final[7] is (N-8,8).
    # The bit placed at (N-8,8) is fs_bits[7].
    # The fixed dark module is matrix[4*version+9][8] added by add_dark_module.
    # The format string placement is distinct.
    # The position matrix[8][N-8] (for N=21, (8,13); N=25, (8,17)) is indeed FS[7]'s copy.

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