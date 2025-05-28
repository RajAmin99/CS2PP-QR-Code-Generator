def print_matrix(matrix):
    for row in matrix:
        print(row)

def format_str_generator(ecl, maskNo):
    eclBits = 00
    if ecl == "L":
        eclBits = "01"
    elif ecl == "M":
        eclBits = "00"
    elif ecl == "Q":
        eclBits = "11"
    elif ecl == "H":
        eclBits = "10"
    print("eclBits: ", eclBits)

    maskBits = bin(maskNo)[2:].zfill(3)
    print("mskbits: ", maskBits)

    fiveBitStr = eclBits + maskBits
    print("fiveBitStr: ", fiveBitStr)


    fifteenBitStr = fiveBitStr + "0000000000"
    print("15str: ", fifteenBitStr)

    if fifteenBitStr.find("1") != -1:
        fifteenBitStr = fifteenBitStr[fifteenBitStr.find("1"):]

    print("fifteenBitStr: ", fifteenBitStr)

    generatorPolynomial = "10100110111"

    result = "111111111111111"

    fifteenBitStr = list(map(int, list(fiveBitStr + "0000000000")))
    generatorPolynomial = list(map(int, list(generatorPolynomial)))

    for x in range(len(fiveBitStr)):
        print("x: ", x)
        if fifteenBitStr[x] == "1":
            for y in range(len(generatorPolynomial)):
                fifteenBitStr[x+y] ^= generatorPolynomial[y]

    remainder = ''.join(map(str, fifteenBitStr[-10:])).zfill(10)

    raw_result = fiveBitStr + remainder

    format_mask = "101010000010010"
    final_result = ''.join(['1' if raw_result[i] != format_mask[i] else '0' for i in range(15)])

    return final_result

def addFormatStr(matrix, formatString):
    print("formatString: ", len(formatString))
    for x in range(len(formatString)):
        print("x: ", x)
        if x == 0:
            print("formatString: ", formatString[x])
            matrix[8][0] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 1:
            print("formatString: ", formatString[x])
            matrix[8][1] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 2:
            matrix[8][2] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 3:
            matrix[8][3] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 4:
            matrix[8][4] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 5:
            matrix[8][5] = int(formatString[x])
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 6:
            matrix[len(matrix)-(x+1)][8] = int(formatString[x])
        elif x == 7:
            matrix[8][7] = int(formatString[x-1])
            matrix[8][len(matrix)-8] = int(formatString[x])
        elif x == 8:
            matrix[8][8] = int(formatString[x-1])
            matrix[8][len(matrix)-7] = int(formatString[x])
        elif x == 9:
            matrix[7][8] = int(formatString[x-1])
            matrix[8][len(matrix)-6] = int(formatString[x])
        elif x == 10:
            matrix[5][8] = int(formatString[x-1])
            matrix[8][len(matrix)-5] = int(formatString[x])
        elif x == 11:
            matrix[4][8] = int(formatString[x-1])
            matrix[8][len(matrix)-4] = int(formatString[x])
        elif x == 12:
            matrix[3][8] = int(formatString[x-1])
            matrix[8][len(matrix)-3] = int(formatString[x])
        elif x == 13:
            matrix[2][8] = int(formatString[x-1])
            matrix[8][len(matrix)-2] = int(formatString[x])
        elif x == 14:
            matrix[1][8] = int(formatString[x-1])
            matrix[0][8] = int(formatString[x])
            matrix[8][len(matrix)-1] = int(formatString[x])


    return matrix

matrix = [[1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1],
[1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1],
[1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
[1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1],
[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
[0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
[0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 1],
[1, 0, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0],
[1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0],
[0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0],
[0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1],
[1, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0],
[1, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0],
[0, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 1, 0],
[0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 1, 0],
[1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 0],
[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 0, 1, 0],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 0],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0],
[1, 0, 1, 1, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1, 0, 0, 0],
[1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0],
[1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0]
]

generatorStr = format_str_generator(ecl="M", maskNo=0)

if __name__ == "__main__":

    generatorStr = format_str_generator(ecl="M", maskNo=4)

    print("gen str: ", generatorStr)
    print("matrix:")
    print_matrix(addFormatStr(matrix, generatorStr))
    print(generatorStr)