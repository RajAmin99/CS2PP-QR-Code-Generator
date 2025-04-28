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
        self.version: int = 0

    def getVersion(self) -> int:
        return self.version

    def versionDetection(self, data):
        if len(data) <= self._capacities[1]:
            self.version = 1
            return 1
        elif len(data) <= self._capacities[2]:
            self.version = 2
            return 2
        else:
            raise ValueError("Data is too long for encoding capabilities")



    def encode(self, data: str):
        match self.versionDetection(data):
            case 1:
                pass
            case 2:
                pass



if __name__ == "__main__":
    input("")
