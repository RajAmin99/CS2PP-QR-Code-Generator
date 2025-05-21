import tkinter as tk
from tkinter import messagebox, Toplevel
from PIL import Image, ImageTk

def show_warning():
    user_input = entry.get()
    if user_input:
        messagebox.showwarning("Warning", f"You entered: {user_input}")
        
        # Open a new window for the QR code
        qr_window = Toplevel(root)
        qr_window.title("Your QR Code")
        qr_window.geometry("300x300")

        # Load an existing QR code image
        qr_image = Image.open("your_qr_code.png")  # <-- Change to your image filename
        qr_photo = ImageTk.PhotoImage(qr_image)

        qr_label = tk.Label(qr_window, image=qr_photo)
        qr_label.image = qr_photo  # Keep reference
        qr_label.pack(expand=True)
    else:
        messagebox.showwarning("Warning", "Entry is empty!")

# Create main window
root = tk.Tk()
root.title("QR Code Generator")
root.geometry("750x750")

# Create entry widget
entry = tk.Entry(root, width=30)
entry.pack(pady=20)

# Create button to trigger warning
warn_button = tk.Button(root, text="Create QR Code", command=show_warning)
warn_button.pack()

# Start the main loop
root.mainloop()
