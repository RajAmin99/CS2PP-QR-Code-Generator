#! python3
"""
This is the DataEncoding.py file, which contains the Encoder class.
This will be used for encoding the data received (likely from the user) and passing it to the matrix builder
"""
from typing import List

class Encoder:
    def __init__(self):
        # Capacities of Bytes before padding
        self._capacities = {
        1: 19, # Version 1
        2: 34 # Version 2
        }
        self.version: int = 1

    def _getVersion(self) -> int:
        return self.version

    def versionDetection(self, data: str):
        byte_length = len(data.encode('iso-8859-1'))
        if byte_length <= self._capacities[1]:
            self.version = 1
            print(f"version: {self.version}\nstring: {data}\nstring length: {len(data)}\nbyte length: {byte_length}\n")
            return 1
        elif byte_length <= self._capacities[2]:
            self.version = 2
            print(f"version: {self.version}\nstring: {data}\nstring length: {len(data)}\nbyte length: {byte_length}\n")
            return 2
        else:
            raise ValueError("Data is too long for encoding capabilities")

    def _str_to_bytes(self, data: str) -> List[int]:
        return list(data.encode('iso-8859-1'))

    def _int_to_bits(self, value: int, length: int) -> List[int]:
        return [(value >> bit) & 1 for bit in range(length - 1, -1, -1)]

    def _add_terminator_and_pad(self, bits: List[int], version: int) -> List[int]:
        """
        Append:
          a) terminator (up to 4 zeros)
          b) zero-bit pad to align to byte boundary
          c) pad codewords 0xEC, 0x11 alternating until capacity filled
        """
        max_bits = self._capacities[version] * 8

        # a) terminator
        terminator_len = min(4, max_bits - len(bits))
        bits += [0] * terminator_len

        # b) align to next byte
        if len(bits) % 8 != 0:
            bits += [0] * (8 - (len(bits) % 8))

        # c) pad codewords
        pad_bytes = []
        pad_patterns = [0xEC, 0x11]
        i = 0
        while len(bits) + len(pad_bytes) * 8 < max_bits:
            pad_bytes.append(pad_patterns[i % 2])
            i += 1

        for b in pad_bytes:
            bits += self._int_to_bits(b, 8)

        return bits

    def _bits_to_codewords(self, bits: List[int]) -> List[int]:
        """Split bit-list into 8-bit integers."""
        return [
            sum(bit << (7 - idx) for idx, bit in enumerate(bits[i:i + 8]))
            for i in range(0, len(bits), 8)
        ]

    def encode_data(self, data: str):
        version = self.versionDetection(data)
        byte_vals = self._str_to_bytes(data)

        bits: List[int] = [0, 1, 0, 0]

        # 2) character count (8 bits for versions 1-9)
        bits += self._int_to_bits(len(byte_vals), 8)

        # 3) data bits
        for b in byte_vals:
            bits += self._int_to_bits(b, 8)

        # 4) terminator, alignment and pad codewords
        bits = self._add_terminator_and_pad(bits, version)

        # 5) chunk into 8-bit codewords
        codewords = self._bits_to_codewords(bits)
        return codewords



if __name__ == "__main__":
    encoder = Encoder()
    data_codewords = encoder.encode_data(input(""))
    print("Data codewords:", data_codewords)
