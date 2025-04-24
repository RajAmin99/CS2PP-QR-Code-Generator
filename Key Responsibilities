### **Module 1: `QRDataEncoder` (Member 1)**  
**Responsibilities**:  
- Convert user input string to **byte mode bits** (ISO-8859-1 encoding).  
- Detect input length to **auto-select QR version** (Version 1 or 2).  
- Generate **mode indicators**, character count bits, and padding.  
- Prepare **data codewords** for error correction.  

**Key Functions/Classes**:  
- `encode_data(input_str: str) -> list`: Returns structured data bits.  
- `detect_qr_version(input_str: str) -> int`: Returns 1 or 2.  

**Complexity**:  
- String-to-binary conversion logic.  
- Version detection based on input length.  

---

### **Module 2: `ErrorCorrectionEngine` (Member 2)**  
**Responsibilities**:  
- Use the `reedsolo` library to generate **Reed-Solomon error correction codewords**.  
- Combine data and ECC codewords into final blocks.  
- Handle codeword adjustments for **Version 2** (larger matrix).  

**Key Functions/Classes**:  
- `generate_ecc(data_codewords: list, version: int) -> list`: Returns full codeword blocks.  
- `split_codewords(blocks: list) -> tuple`: Separates data and ECC codewords.  

**Complexity**:  
- Integration of `reedsolo` library.  
- Version-specific codeword calculations.  

---

### **Module 3: `QRMatrixBuilder` (Member 3)**  
**Responsibilities**:  
- Build the **QR matrix** with finder patterns, timing patterns, alignment patterns, and dark module.  
- Apply **masking patterns** (all 8 masks for Version 2).  
- Calculate **penalty scores** and select the optimal mask.  
- Generate a text-based or visual representation of the QR code.  

**Key Functions/Classes**:  
- `build_matrix(data_ecc_blocks: list, version: int) -> np.array`: Returns the QR matrix.  
- `apply_masking(matrix: np.array, mask_id: int) -> np.array`: Applies a mask pattern.  
- `calculate_penalty(matrix: np.array) -> int`: Returns penalty score.  

**Complexity**:  
- Matrix assembly with reserved areas.  
- Masking logic and penalty scoring.  

---

### **Module 4: `GUIEnhancements` (Member 4)**  
**Responsibilities**:  
- Build a **GUI (Tkinter) or website (Flask)** for user interaction.  
- Allow users to input text, customize QR appearance (colors, shapes), and view the QR code.  
- Implement **step-by-step visualization** of QR creation.  
- Display data protection warnings.  

**Key Functions/Classes**:  
- `QRGeneratorApp`: GUI class with input fields and display.  
- `generate_qr(input_str: str, color: str) -> None`: Renders the QR code.  
- `show_creation_steps(matrix: np.array) -> None`: Slideshow of QR assembly.  

**Complexity**:  
- GUI event handling and rendering.  
- Integration with other modules for real-time updates.  

---

### **Integration & Collaboration**  
1. **Workflow**:  
   - `QRDataEncoder` → `ErrorCorrectionEngine` → `QRMatrixBuilder` → `GUIEnhancements`.  
2. **Shared Tasks**:  
   - **Documentation**: Each member writes their section of the `README.md` (e.g., Member 1 explains encoding, Member 4 explains GUI).  
   - **Testing**: All members test their modules and cross-validate integration.  
3. **Equal Coding Effort**:  
   - Each module has ~200-300 lines of code (Python classes with methods).  
   - All modules are critical to the final product (no "easy" tasks).  