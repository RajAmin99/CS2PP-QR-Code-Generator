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

    fifteenBitStr = fifteenBitStr[fifteenBitStr.find("1"):]

    print("fifteenBitStr: ", fifteenBitStr)

    generatorPolynomial = "10100110111"

    result = "111111111111111"
    generatorPolynomialPadded = generatorPolynomial

    while len(result) > 11:
        print(len(result))

        for x in range(len(fifteenBitStr) - len(generatorPolynomial)):
            print(x, generatorPolynomial)
            generatorPolynomialPadded = generatorPolynomialPadded + "0"

            print("generatorPolynomialPadded: ", generatorPolynomialPadded)
        print("fiteenBitStr: ", fifteenBitStr)

        result = int(generatorPolynomialPadded,2) ^ int(fifteenBitStr,2)
        result = '{0:b}'.format(result)

        result = result[result.find("1"):]

        print("result: ", result)

    result = int(generatorPolynomial,2) ^ int(result,2)
    result = '{0:b}'.format(result)

    print("result: ", result)

    if len(str(result)) < 10:
        print("hit: " + str(result))
        for x in range(10 - len(str(result))):
            result = "0" + str(result)

    print("result: ", result)
    print("fiveBitStr: ", fiveBitStr)

    finalResult = fiveBitStr + result

    print("finalResult: ", finalResult)

    finalResult = int(finalResult, 2) ^ int("101010000010010",2)
    finalResult = '{0:b}'.format(finalResult)

    print("finalResult 2: ", finalResult)

    return finalResult

def addFormatStr(matrix, formatString):
    print("formatString: ", len(formatString))
    for x in range(len(formatString)):
        print("x: ", x)
        if x == 0:
            print("formatString: ", formatString[x])
            matrix[8][0] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 1:
            print("formatString: ", formatString[x])
            matrix[8][1] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 2:
            matrix[8][2] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 3:
            matrix[8][3] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 4:
            matrix[8][4] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 5:
            matrix[8][5] = formatString[x]
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 6:
            matrix[len(matrix)-(x+1)][8] = formatString[x]
        elif x == 7:
            matrix[8][7] = formatString[x-1]
            matrix[8][len(matrix)-8] = formatString[x]
        elif x == 8:
            matrix[8][8] = formatString[x-1]
            matrix[8][len(matrix)-7] = formatString[x]
        elif x == 9:
            matrix[7][8] = formatString[x-1]
            matrix[8][len(matrix)-6] = formatString[x]
        elif x == 10:
            matrix[5][8] = formatString[x-1]
            matrix[8][len(matrix)-5] = formatString[x]
        elif x == 11:
            matrix[4][8] = formatString[x-1]
            matrix[8][len(matrix)-4] = formatString[x]
        elif x == 12:
            matrix[3][8] = formatString[x-1]
            matrix[8][len(matrix)-3] = formatString[x]
        elif x == 13:
            matrix[2][8] = formatString[x-1]
            matrix[8][len(matrix)-2] = formatString[x]
        elif x == 14:
            matrix[1][8] = formatString[x-1]
            matrix[0][8] = formatString[x]
            matrix[8][len(matrix)-1] = formatString[x]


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


if __name__ == "__main__":

    generatorStr = format_str_generator(ecl="M", maskNo=4)

    print("gen str: ", generatorStr)
    print("matrix:")
    print_matrix(addFormatStr(matrix, generatorStr))
    print(generatorStr)