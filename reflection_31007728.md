# Reflection: 31007728

My personal work involved developing the entire display.py file, which handles all GUI elements and QR code rendering. This included functions for custom colors and a toggle to say if they wanted a slideshow. I also implemented the display logic within main.py accordingly.

When setting out initially, I used AI (chatgpt) to help me set out key features and give me some ideas. For example, the "settings" button was created as an idea from AI, then I implemented this into our own program, in a way that suited us.

My design process prioritised modularity, separating display concerns into seperate functions where possible. The step-by-step slideshow feature was designed to offer clear educational insight into the QR code's construction process, hopefully this makes it useful to someone who wants to learn throughout the generation of the QR code.

These contributions are instrumental, providing the essential visual output of the QR code, without this there would be no output and the QR code would be created but not displayed.

Key challenges included mastering PyQt5 layouts for the dialogs, optimising the matrix_to_colored_qpixmap rendering for efficiency, and managing the detailed logic required for accurately capturing each step in the slideshow generation in main.py.

If I were to revise, I would explore enhancing slideshow interactivity, for instance, by adding next/previous step controls within the Slideshow display instead of displaying all stages at the same time.