import tkinter as tk
from tkinter import messagebox

def show_warning():
    user_input = entry.get()
    if user_input:
        messagebox.showwarning("Warning", f"You entered: {user_input}")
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

