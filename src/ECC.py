from reedsolo import RSCodec
import DataEncoding

class ErrorCorrectionEngine:
    def __init__(self):
        # define the maximum number of bytes that each version supports
        self.version_thresholds = {
            1: 19,  # V1 supports 19 bytes for a 21x21 matrix
            2: 34   # V2 supports 34 bytes for a 25x25 matrix
        }
        # Econfiguring ECC codewords for levels L and M depending on version
        self.ecc_config = {
            1: {"ecc_level": "L", "nsym": 7},   # 7 ECC codewords
            2: {"ecc_level": "M", "nsym": 10}    # 10 ECC codewords
        }

    def _detect_version(self, data: bytes) -> int:
        # private function within the class for detecting which ECC version to use
        length = len(data)
        # selection statement for deciding if V1, V2 or error handling
        if length <= self.version_thresholds[1]:
            return 1  # V1 (21x21)
        elif length <= self.version_thresholds[2]:
            return 2  # V2 (25x25)
        else:
            raise ValueError(f"Input too long ({length} bytes). Max for Version 2 is 34 bytes.")

    def generate_ecc(self, data: bytes) -> dict:
        # detect ECC version
        version = self._detect_version(data)
        # define ECC version detected for this data
        config = self.ecc_config[version]
        rs = RSCodec(nsym=config["nsym"])
        # encode data using the Reed-Solomon library function given the predefined params
        encoded = rs.encode(data)
        # return encoded data along with the parameters used during encoding
        return {
            "data": data,
            "ecc_codewords": encoded[-config["nsym"] :],
            "version": version,
            "ecc_level": config["ecc_level"],
            "total_codewords": len(encoded)
        }

if __name__ == "__main__":
    engine = ErrorCorrectionEngine()
    # uncomment once connected with module 1 (Encoder Class)
    encoder = DataEncoding.Encoder()
    user_input = input("input url here: ")
    data_bytes = encoder.encode_data(user_input)
    data_codewords = engine.generate_ecc(data_bytes)
    print("Data after error correction: ", data_codewords)

    def test_version1_auto_detect():
        engine = ErrorCorrectionEngine()
        data = b"HELLO"  # 5 bytes (fits Version 1)
        result = engine.generate_ecc(data)

        assert result["version"] == 1
        assert result["ecc_level"] == "L"
        assert len(result["ecc_codewords"]) == 7

    def test_version2_auto_detect():
        engine = ErrorCorrectionEngine()
        data = b"THIS_IS_A_LONGER_STRING_FOR_VER"  # 35 bytes (needs Version 2)
        result = engine.generate_ecc(data)

        assert result["version"] == 2
        assert result["ecc_level"] == "M"
        assert len(result["ecc_codewords"]) == 10

    def test_input_too_long():
        engine = ErrorCorrectionEngine()
        data = b"THIS_IS_A_LONGER_STRING_FOR_VERSION_2"  # Exceeds Version 2's 34-byte limit
        try:
            engine.generate_ecc(data)
            assert False, "Should raise ValueError"
        except ValueError as e:
            assert "Input too long" in str(e)


