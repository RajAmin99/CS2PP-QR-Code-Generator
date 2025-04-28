#! python3
"""
This is the DataEncoding.py file, which contains the Encoder class.
This will be used for encoding the data received (likely from the user) and passing it to the matrix builder
"""
class Encoder:
    def __init__(self):
        # Capacities of Bytes before padding
        self._capacities = {
        1: 19, # Version 1
        2: 34 # Version 2
        }
        self.version: int = 1

    def getVersion(self) -> int:
        return self.version

    def versionDetection(self, data: str):
        byte_length = len(data.encode('iso-8859-1'))
        if byte_length <= self._capacities[1]:
            self.version = 1
            return 1
        elif byte_length <= self._capacities[2]:
            self.version = 2
            return 2
        else:
            raise ValueError("Data is too long for encoding capabilities")


    @classmethod
    def encode(cls, data: str):
        match cls.versionDetection(data):
            case 1:
                pass
            case 2:
                pass



if __name__ == "__main__":
    print(Encoder.encode(example := "Hello"))
