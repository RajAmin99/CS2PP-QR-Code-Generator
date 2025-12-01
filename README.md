<div style="background-image: url('https://i.imgur.com/XJyJYRR.jpeg'); background-attachment: fixed;">
<span style="align:centre; color: #42088c; font-size: 20px; font-family: Consolas, monospace;">

<div>

# CS2PP CW2 Practical B Group 07
## QR CODE COURSEWORK

https://csgitlab.reading.ac.uk/er005096/cs2pp-cw2-practical-b-group-07

https://github.com/RajAmin99/CS2PP-QR-Code-Generator

Module Code: CS2PP

Assignment report Title: QR Code Generator

Student Number (e.g., 25098635): 31007728, 32005096, 32000291, 32018389

Actual hrs spent for the assignment: ~30 each

Which Artificial Intelligence tools used: Deepseek, ChatGPT

</div>

### Operating Instructions and Functionality

<div>
The program runs from "main.py", which contains the main function. It leverages several modules to create a QR code generator:
<ul>
    <li><b>DataEncoding.py:</b> Handles the conversion of input text into byte mode, determines the appropriate QR code version (1 or 2), and adds necessary padding and terminator bits.</li>
    <li><b>ECC.py:</b> Integrates Reed-Solomon error correction using the <code>reedsolo</code> library and manages mask pattern application and evaluation.</li>
    <li><b>MatrixBuilder.py:</b> Assembles the data and error correction bits into the final 2D QR matrix structure, adding finder patterns, timing patterns, and other required elements.</li>
    <li><b>Format_String_Generator.py:</b> Calculates and places the format string, indicating the error correction level and mask pattern used.</li>
    <li><b>display.py:</b> Creates the graphical user interface (GUI) using PyQt5, allowing users to input text and view the generated QR code.</li>
</ul>
The "main.py" script imports these modules and uses them to generate a GUI where the user can submit text. The program supports QR Code Versions 1 and 2, meaning input length is limited. If the input is too long, the GUI will display an error message, allowing the user to correct their input. Upon successful generation, the QR code image is displayed in a message box. The GUI is designed for user-friendliness, with clearly labelled buttons and a conventional layout. To run the application, ensure Python and the necessary libraries (PyQt5, reedsolo, Pillow) are installed, and then execute <code>python src/main.py</code> from your terminal.
</div>

### Summary of Programming Techniques

<div>
<dl style="color: #42088c; font-family: Consolas, monospace;">
    <dt><b>Imperative Programming</b></dt>
    <dd>The core logic follows an imperative style, executing a sequence of steps: get input, encode data, generate ECC, build matrix, apply mask, generate format string, display QR code. This is evident in "main.py"s "generate_qr_code" function and the helper functions within "DataEncoding.py" and "Format_String_Generator.py".</dd>
    <dt><b>Functional Programming</b></dt>
    <dd>Functional concepts are used, notably in "ECC.py" where lambda functions define the eight different mask patterns. These functions take coordinates (i, j) and return a boolean, acting as pure functions for applying masks. Helper functions like <code>_str_to_bytes</code> and <code>_int_to_bits</code> in "DataEncoding.py" also lean towards a functional approach by transforming input to output without side effects.</dd>
    <dt><b>Object-Oriented Programming</b></dt>
    <dd>Classes are used to encapsulate functionality. <code>DataEncoding.Encoder</code> manages data encoding and version detection. <code>ECC.ErrorCorrectionEngine</code> handles error correction and mask evaluation. <code>display.QRApp</code> and <code>display.QRCodeDialog</code> manage the GUI components using PyQt5's class-based structure. "main.FullQRApp" inherits from "QRApp" to integrate the full QR generation logic. This approach promotes modularity and reusability.</dd>
</dl>
</div>

### Summary of Social, Legal and Ethical Concepts

<div>
QR codes can be exploited by malicious actors for phishing or distributing malware, posing a significant risk, especially concerning personal data. Our program prioritises user awareness and safety. It does not store any user input data, and the generated QR codes are displayed temporarily, not saved to files, minimising data leakage risks and adhering to data protection principles. Crucially, the GUI includes a clear warning label about the potential dangers of scanning untrusted QR codes. Before generating a code, a confirmation dialog box appears, reinforcing this warning and asking the user to confirm they understand the risks before proceeding. This addresses ethical concerns by promoting transparency and risk mitigation. In terms of social considerations, while the core functionality is present, enhancements for broader accessibility and inclusivity (such as customizable colours or shapes) and educational features (like step-by-step visualizations) were not implemented, as noted in our 'Weaknesses' section. However, the inclusion of user warnings contributes to digital literacy by raising awareness of potential risks.
</div>

### Weaknesses and Flaws

<div>
While functional, the application has several limitations:
<ul>
    <li><b>Version Limitation:</b> Only supports QR Code Versions 1 and 2, restricting the maximum input string length significantly. Longer inputs will result in an error.</li>
    <li><b>Basic GUI:</b> The user interface is functional but lacks advanced features or customisation options. While the coursework brief mentions inclusive customisation as an enhancement, this has not been implemented.</li>
    <li><b>Format String Generation:</b> The "Format_String_Generator.py" module uses a complex and potentially fragile method for calculating and placing the format string, involving string-based XOR operations and hardcoded indices. This could be prone to errors and is difficult to maintain.</li>
    <li><b>Dependency Issues:</b> The program relies on specific versions of Python and external libraries ("PyQt5", "reedsolo", "Pillow"). Changes in these dependencies could break functionality.</li>
    <li><b>Error Handling:</b> While it handles overly long input, more granular error handling (e.g., for unsupported characters, though 'iso-8859-1' is broad) is limited.</li>
    <li><b>Potential Misuse:</b> Like any QR generator, it could potentially be used to generate codes leading to harmful websites, although we warn users, the tool itself doesn't prevent this.</li>
</ul>
</div>

### Data Integrity and Security

<div>
The application takes several steps to manage data and security:
<ul>
    <li><b>Input Handling:</b> The program checks for empty input and validates input length against Version 1 and 2 capacities, raising a "ValueError" if it's too long. It uses 'iso-8859-1' encoding.</li>
    <li><b>Error Handling:</b> Basic error handling is present in "main.py" via a try-except block to catch issues during generation and display them in a "QMessageBox".</li>
    <li><b>Data Minimisation:</b> No user data is stored or saved. Its only used during the QR code generation and display process.</li>
    <li><b>User Warnings:</b> Explicit warnings about potential QR code risks (phishing, malware) are displayed in the GUI and a confirmation dialog, promoting user awareness and caution.</li>
    <li><b>ECC Implementation:</b> Reed-Solomon error correction is used (Level L for V1 and for V2), which ensures the QR code can withstand some damage or distortion and still be scannable, preserving data integrity to a degree.</li>
</ul>
</div>

### Real-Life Suitability

<div>
This application is suitable for generating basic QR codes for non-critical, real-world functions like:
<ul>
    <li>Sharing short URLs or text snippets quickly.</li>
    <li>Educational demonstrations of QR code principles.</li>
    <li>Simple information display in contexts where space or data volume isn't a major concern.</li>
</ul>
However, its limitations (Versions 1/2 only, basic GUI, lack of advanced features like logos or colour/shape customisation) make it unsuitable for:
<ul>
    <li>Applications requiring large amounts of data (e.g., complex contact cards, long Wi-Fi credentials).</li>
    <li>Professional marketing campaigns demanding high customisation and branding.</li>
    <li>High-security environments where advanced encoding or encryption might be needed.</li>
    <li>Situations requiring higher QR versions or specific error correction levels beyond L.</li>
</ul>
</div>

### Intermediate Proofs

<div>
![Version 1 QR Code](data/version1.png)
Version 1 QR Code ("www.google.com")

![Version 2 QR Code](data/version2.png)
Version 2 QR Code ("https://www.google.com")

![Version 2 QR Code Customised](data/version2CustomColours.png)
Version 2 QR Code Customised with Colours ("https://www.google.com")

![Version 2 QR Code Customised with Slideshow](data/version2SlideShow.png)
Version 2 QR Code Customised with Colours and Slideshow ("https://www.google.com")

</div>

### Screen-Recording of Usage

<div>
![Screen Recording of Usage](data/ScreenRecording.gif)

Screen Recording demonstrating usage of program.
</div>

### References

<div>
<ul>
    <li>Thonky.com QR Code Tutorial: <a href="https://www.thonky.com/qr-code-tutorial/">https://www.thonky.com/qr-code-tutorial/</a></li>
    <li>Reed-Solomon Error Correction: <a href="https://en.wikipedia.org/wiki/Reed%E2%80%93Solomon_error_correction">https://en.wikipedia.org/wiki/Reed%E2%80%93Solomon_error_correction</a></li>
</ul>
</div>

</span>
</div>
