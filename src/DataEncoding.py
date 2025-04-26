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

    def versionDetection(self, data):
        if len(data) <= self._capacities[1]:
            return 1
        elif len(data) <= self._capacities[2]:
            return 2
        else:
            raise ValueError("Data is too long for the current versioning system.")





    def encode(self, data):
        pass


if __name__ == "__main__":
    input("")
