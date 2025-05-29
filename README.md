<div style="background-image: url('https://i.imgur.com/XJyJYRR.jpeg'); background-attachment: fixed;">
<span style="align:centre; color: #42088c; font-size: 20px; font-family: Consolas, monospace;">

<div>

# CS2PP CW2 Practical B Group 07
## QR CODE COURSEWORK

</div>

### Operating Instructions and Functionality

<div>
The program runs from "main.py", which contains the main function. It leverages several modules to create a QR code generator:
<ul>
    <li><b>DataEncoding.py:</b> Handles the conversion of input text into byte mode, determines the appropriate QR code version (1 or 2), and adds necessary padding and terminator bits[cite: 35, 47].</li>
    <li><b>ECC.py:</b> Integrates Reed-Solomon error correction using the <code>reedsolo</code> library and manages mask pattern application and evaluation[cite: 36, 48].</li>
    <li><b>MatrixBuilder.py:</b> Assembles the data and error correction bits into the final 2D QR matrix structure, adding finder patterns, timing patterns, and other required elements[cite: 37].</li>
    <li><b>Format_String_Generator.py:</b> Calculates and places the format string, indicating the error correction level and mask pattern used[cite: 37].</li>
    <li><b>display.py:</b> Creates the graphical user interface (GUI) using PyQt5, allowing users to input text and view the generated QR code[cite: 43].</li>
</ul>
The "main.py" script imports these modules and uses them to generate a GUI where the user can submit text[cite: 44]. The program supports QR Code Versions 1 and 2, meaning input length is limited[cite: 47]. If the input is too long, the GUI will display an error message, allowing the user to correct their input. Upon successful generation, the QR code image is displayed in a message box[cite: 46]. The GUI is designed for user-friendliness, with clearly labelled buttons and a conventional layout[cite: 44]. To run the application, ensure Python and the necessary libraries (PyQt5, reedsolo, Pillow) are installed, and then execute <code>python main.py</code> from your terminal.
</div>

### Summary of Programming Techniques

<div>
<dl style="color: #42088c; font-family: Consolas, monospace;">
    <dt><b>Imperative Programming</b></dt>
    <dd>The core logic follows an imperative style, executing a sequence of steps: get input, encode data, generate ECC, build matrix, apply mask, generate format string, display QR code. This is evident in "main.py"s "generate_qr_code" function and the helper functions within "DataEncoding.py" and "Format_String_Generator.py"[cite: 7].</dd>
    <dt><b>Functional Programming</b></dt>
    <dd>Functional concepts are used, notably in "ECC.py" where lambda functions define the eight different mask patterns[cite: 48]. These functions take coordinates (i, j) and return a boolean, acting as pure functions for applying masks. Helper functions like <code>_str_to_bytes</code> and <code>_int_to_bits</code> in "DataEncoding.py" also lean towards a functional approach by transforming input to output without side effects[cite: 7].</dd>
    <dt><b>Object-Oriented Programming</b></dt>
    <dd>Classes are used to encapsulate functionality. <code>DataEncoding.Encoder</code> manages data encoding and version detection. <code>ECC.ErrorCorrectionEngine</code> handles error correction and mask evaluation. <code>display.QRApp</code> and <code>display.QRCodeDialog</code> manage the GUI components using PyQt5's class-based structure. "main.FullQRApp" inherits from "QRApp" to integrate the full QR generation logic. This approach promotes modularity and reusability[cite: 7].</dd>
</dl>
</div>

### Summary of Social, Legal and Ethical Concepts

<div>
QR codes can be exploited by malicious actors for phishing or distributing malware, posing a significant risk, especially concerning personal data. Our program prioritises user awareness and safety[cite: 56]. It does not store any user input data, and the generated QR codes are displayed temporarily, not saved to files, minimising data leakage risks and adhering to data protection principles[cite: 45, 56]. Crucially, the GUI includes a clear warning label about the potential dangers of scanning untrusted QR codes[cite: 45]. Before generating a code, a confirmation dialog box appears, reinforcing this warning and asking the user to confirm they understand the risks before proceeding. This addresses ethical concerns by promoting transparency and risk mitigation[cite: 56]. In terms of social considerations, while the core functionality is present, enhancements for broader accessibility and inclusivity (such as customizable colours or shapes) [cite: 50] and educational features (like step-by-step visualizations) [cite: 49] were not implemented, as noted in our 'Weaknesses' section. However, the inclusion of user warnings contributes to digital literacy by raising awareness of potential risks[cite: 45, 56].
</div>

### Weaknesses and Flaws

<div>
While functional, the application has several limitations:
<ul>
    <li><b>Version Limitation:</b> Only supports QR Code Versions 1 and 2, restricting the maximum input string length significantly[cite: 47]. Longer inputs will result in an error[cite: 47].</li>
    <li><b>Basic GUI:</b> The user interface is functional but lacks advanced features or customisation options[cite: 57]. While the coursework brief mentions inclusive customisation as an *enhancement*, this has not been implemented[cite: 50, 57].</li>
    <li><b>Format String Generation:</b> The "Format_String_Generator.py" module uses a complex and potentially fragile method for calculating and placing the format string, involving string-based XOR operations and hardcoded indices. This could be prone to errors and is difficult to maintain[cite: 57].</li>
    <li><b>No Step-by-Step Display:</b> The *enhancement* feature to show a step-by-step visualisation of the QR code creation process is not implemented[cite: 49, 57].</li>
    <li><b>Dependency Issues:</b> The program relies on specific versions of Python and external libraries ("PyQt5", "reedsolo", "Pillow"). Changes in these dependencies could break functionality[cite: 57].</li>
    <li><b>Error Handling:</b> While it handles overly long input, more granular error handling (e.g., for unsupported characters, though 'iso-8859-1' is broad) is limited[cite: 57, 58].</li>
    <li><b>Potential Misuse:</b> Like any QR generator, it could potentially be used to generate codes leading to harmful websites, although we warn users, the tool itself doesn't prevent this[cite: 57].</li>
</ul>
</div>

### Data Integrity and Security

<div>
The application takes several steps to manage data and security:
<ul>
    <li><b>Input Handling:</b> The program checks for empty input and validates input length against Version 1 and 2 capacities, raising a "ValueError" if it's too long[cite: 58]. It uses 'iso-8859-1' encoding[cite: 58].</li>
    <li><b>Error Handling:</b> Basic error handling is present in "main.py" via a try-except block to catch issues during generation and display them in a "QMessageBox"[cite: 58].</li>
    <li><b>Data Minimisation:</b> No user data is stored or saved; it exists only transiently during the QR code generation and display process[cite: 58].</li>
    <li><b>User Warnings:</b> Explicit warnings about potential QR code risks (phishing, malware) are displayed in the GUI and a confirmation dialog, promoting user awareness and caution[cite: 45, 58].</li>
    <li><b>ECC Implementation:</b> Reed-Solomon error correction is used (Level L for V1, assumed M for V2), which ensures the QR code can withstand some damage or distortion and still be scannable, preserving data integrity to a degree[cite: 36, 58].</li>
</ul>
</div>

### Real-Life Suitability

<div>
This application is suitable for generating basic QR codes for non-critical, real-world functions like:
<ul>
    <li>Sharing short URLs or text snippets quickly[cite: 59].</li>
    <li>Educational demonstrations of QR code principles (though it lacks the step-by-step feature)[cite: 59].</li>
    <li>Simple information display in contexts where space or data volume isn't a major concern[cite: 59].</li>
</ul>
However, its limitations (Versions 1/2 only, basic GUI, lack of advanced features like logos or colour/shape customisation) make it unsuitable for:
<ul>
    <li>Applications requiring large amounts of data (e.g., complex contact cards, long Wi-Fi credentials)[cite: 59].</li>
    <li>Professional marketing campaigns demanding high customisation and branding[cite: 59].</li>
    <li>High-security environments where advanced encoding or encryption might be needed[cite: 59].</li>
    <li>Situations requiring higher QR versions or specific error correction levels beyond L (V1) and M (V2)[cite: 59].</li>
</ul>
</div>

### Intermediate Proofs

<div>
Here we demonstrate the functionality for the test string "HELLO" (Version 1, ECC L, Mask 0)[cite: 60]:

1.  **Data Encoding ("DataEncoding.py")**[cite: 60]:
    * Input: "HELLO"
    * Bytes ("_str_to_bytes"): "[72, 69, 76, 76, 79]" (Length 5)
    * Version ("versionDetection"): 1 (5 <= 19)
    * Mode Bits: "0100" (Byte Mode)
    * Character Count Bits (8 bits): "00000101" (5)
    * Data Bits: "01001000 01000101 01001100 01001100 01001111"
    * Combined Bits: "0100 00000101 01001000 01000101 01001100 01001100 01001111" (52 bits)
    * Add Terminator & Pad ("_add_terminator_and_pad"):
        * Terminator: "0000" (56 bits)
        * Pad to Byte: Already aligned.
        * Pad Codewords (0xEC, 0x11): 12 bytes added to reach 152 bits (19 codewords).
    * Final Data Codewords (19 total): "[72, 69, 76, 76, 79, 0, 236, 17, 236, 17, 236, 17, 236, 17, 236, 17, 236, 17]"

2.  **Error Correction ("ECC.py")**[cite: 60]:
    * Input: 19 data codewords.
    * Version 1, ECC L: Requires 7 ECC codewords[cite: 36].
    * "RSCodec(nsym=7).encode(data)" is called.
    * Output: 26 total codewords (19 data + 7 ECC). (Exact ECC values depend on "reedsolo" implementation).

3.  **Matrix Building ("MatrixBuilder.py")**[cite: 60]:
    * A 21x21 matrix is initialised[cite: 37].
    * Finder patterns (7x7) are placed at top-left, top-right, and bottom-left[cite: 37].
    * Separators (white) are placed around finder patterns[cite: 37].
    * Timing patterns (alternating black/white) are placed between finder patterns[cite: 37].
    * The Dark Module is added[cite: 37].
    * Format Information areas are reserved[cite: 37].
    * The 26 codewords (208 bits) are placed in a zigzag pattern, skipping reserved areas[cite: 37].

4.  **Format String ("Format_String_Generator.py")**[cite: 60]:
    * ECL = L (01), Mask = 0 (000).
    * 5-bit string: "01000".
    * Polynomial division and XOR with mask "101010000010010" is performed to get the final 15-bit format string.
    * This string is placed in the reserved Format Information areas[cite: 37].

5.  **Masking ("ECC.py")**[cite: 60]:
    * The chosen mask (Pattern 0: "(i + j) % 2 == 0") is applied[cite: 38].
    * Modules *not* in protected areas (finders, timing, format) are flipped if "(row + col) % 2 == 0"[cite: 38].
    * This results in the final scannable QR matrix.

</div>

### Screen-Recording of Usage

<div>
![output sample](./sample.gif) [cite: 61, 62]
</div>

</span>
</div>