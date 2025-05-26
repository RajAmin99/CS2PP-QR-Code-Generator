from reedsolo import RSCodec

class ErrorCorrectionEngine:
    def __init__(self):
        self.version_thresholds = {
            1: 19,# V1 up to 19 bytes (21x21 matrix)
            2: 34# V2 up to 34 bytes (25x25 matrix)
        }
        
        # error correction configuration for each version
        self.ecc_config = {
            1: {"ecc_level": "L", "nsym": 7},# 7 error correction codewords for V1
            2: {"ecc_level": "M", "nsym": 10}# 10 error correction codewords for V2
        }

        # QR code standard mask patterns
        self.mask_patterns = {
            0: lambda i, j: (i + j) % 2 == 0,
            1: lambda i, j: i % 2 == 0,
            2: lambda i, j: j % 3 == 0,
            3: lambda i, j: (i + j) % 3 == 0,
            4: lambda i, j: (i // 2 + j // 3) % 2 == 0,
            5: lambda i, j: (i * j) % 2 + (i * j) % 3 == 0,
            6: lambda i, j: ((i * j) % 2 + (i * j) % 3) % 2 == 0,
            7: lambda i, j: ((i + j) % 2 + (i * j) % 3) % 2 == 0
        }

    def _detect_version(self, data: bytes) -> int:
        # determine the minimum QR version needed for this data
        length = len(data)
        if length <= self.version_thresholds[1]:
            return 1  # Use V1 (21x21 matrix)
        elif length <= self.version_thresholds[2]:
            return 2  # Use V2 (25x25 matrix)
        else:
            raise ValueError(f"Input too long ({length} bytes). Max for Version 2 is 34 bytes.")

    def generate_ecc(self, data: bytes) -> dict:
        # generate error correction codewords for the input data
        version = self._detect_version(data)
        config = self.ecc_config[version]
        rs = RSCodec(nsym=config["nsym"])
        encoded = rs.encode(data)
        return {
            "data": data,
            "ecc_codewords": encoded[-config["nsym"] :],
            "version": version,
            "ecc_level": config["ecc_level"],
            "total_codewords": len(encoded)
        }

# penalty scoring and multiple masking (optional portion)
    
    def evaluate_masks(self, qr_matrix: list, protected_areas: set) -> dict:
        # test all 8 mask patterns to find the optimal one
        best_pattern = None
        lowest_penalty = float('inf')
        best_result_matrix = None
        for pattern_id in self.mask_patterns:
            # apply current mask pattern
            masked_matrix = self._apply_mask_pattern(
                qr_matrix, 
                pattern_id, 
                protected_areas
            )
            current_penalty = self._calculate_mask_penalty(masked_matrix)
            if current_penalty < lowest_penalty:
                best_pattern = pattern_id
                lowest_penalty = current_penalty
                best_result_matrix = masked_matrix
        return {
            "best_mask": best_pattern,
            "penalty": lowest_penalty,
            "masked_matrix": best_result_matrix
        }

    def _apply_mask_pattern(self, matrix: list, pattern_id: int, protected_cells: set) -> list:
        # apply a specific mask pattern to the QR matrix
        size = len(matrix)
        masked_matrix = [row.copy() for row in matrix]
        for row in range(size):
            for col in range(size):
                if (row, col) in protected_cells:
                    continue
                # flip module if mask condition is true
                if self.mask_patterns[pattern_id](row, col):
                    masked_matrix[row][col] ^= 1
                    
        return masked_matrix

    def _calculate_mask_penalty(self, matrix: list) -> int:
        # calculate penalty score for QR code mask evaluation
        total_penalty = 0
        size = len(matrix)
        # penalize consecutive same-color modules
        for row in matrix:
            total_penalty += self._score_consecutive_modules(row)
        for column in zip(*matrix):
            total_penalty += self._score_consecutive_modules(column)
        # penalize 2x2 blocks of same color
        total_penalty += self._score_solid_blocks(matrix)
        # penalize finder-pattern lookalikes
        total_penalty += self._score_finder_patterns(matrix)
        # penalize unbalanced dark/light ratio
        total_penalty += self._score_color_balance(matrix)
        return total_penalty

    def _score_consecutive_modules(self, module_line: list) -> int:
        # calculate penalty for runs of same-color modules
        penalty = 0
        current_run = 1
        for i in range(1, len(module_line)):
            if module_line[i] == module_line[i-1]:
                current_run += 1
            else:
                if current_run >= 5:
                    penalty += 3 + (current_run - 5)
                current_run = 1
        if current_run >= 5:
            penalty += 3 + (current_run - 5)
        return penalty

    def _score_solid_blocks(self, matrix: list) -> int:
        # penalize 2x2 blocks of identical modules
        penalty = 0
        size = len(matrix)
        for row in range(size - 1):
            for col in range(size - 1):
                if (matrix[row][col] == matrix[row+1][col] == 
                    matrix[row][col+1] == matrix[row+1][col+1]):
                    penalty += 3
        return penalty

    def _score_finder_patterns(self, matrix: list) -> int:
        # penalize accidental finder-pattern sequences
        penalty = 0
        finder_sequence = [1, 0, 1, 1, 1, 0, 1]
        for row in matrix:
            penalty += 40 * self._count_sequence(row, finder_sequence)
        for column in zip(*matrix):
            penalty += 40 * self._count_sequence(column, finder_sequence)
        return penalty

    def _score_color_balance(self, matrix: list) -> int:
        # penalize heavily unbalanced dark/light ratios
        total_modules = len(matrix) ** 2
        dark_modules = sum(sum(row) for row in matrix)
        dark_percent = (dark_modules / total_modules) * 100
        return int(10 * (abs(dark_percent - 50) // 5))

    def _count_sequence(self, sequence: list, pattern: list) -> int:
        # count occurrences of a specific pattern in a sequence
        count = 0
        pattern_length = len(pattern)
        for i in range(len(sequence) - pattern_length + 1):
            if sequence[i:i+pattern_length] == pattern:
                count += 1
        return count
