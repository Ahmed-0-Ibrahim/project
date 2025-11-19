"""
Test Tkinter installation
"""

import tkinter as tk
from tkinter import messagebox

def test_tkinter():
    """Test if Tkinter works"""
    try:
        root = tk.Tk()
        root.title("Tkinter Test")
        root.geometry("400x300")
        
        label = tk.Label(
            root,
            text="✅ Tkinter يعمل بشكل صحيح!\nTkinter is working correctly!",
            font=("Arial", 14),
            pady=50
        )
        label.pack()
        
        button = tk.Button(
            root,
            text="إغلاق / Close",
            command=root.quit,
            font=("Arial", 12),
            padx=20,
            pady=10
        )
        button.pack()
        
        # Center window
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        print("Tkinter test window opened!")
        root.mainloop()
        print("Test completed successfully!")
        return True
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_tkinter()

