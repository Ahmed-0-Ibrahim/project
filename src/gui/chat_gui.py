"""
Chat GUI using Tkinter
Responsible Developer: Yousef Mohamed
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import requests
import json
from datetime import datetime

class ChatGUI:
    """Chat interface using Tkinter"""
    
    def __init__(self, root, api_url="http://localhost:8000"):
        """
        Initialize the chat GUI
        
        Args:
            root: Tkinter root window
            api_url: Base URL for the API
        """
        self.root = root
        self.api_url = api_url
        self.conversation_id = None
        self.current_language = "ar"
        
        self.setup_window()
        self.create_widgets()
        self.start_conversation()
    
    def setup_window(self):
        """Setup the main window"""
        self.root.title("AI-powered Education and Career Guidance Platform - منصة التوجيه التعليمي والمهني")
        self.root.geometry("800x700")
        self.root.configure(bg="#f0f0f0")
        
        # Make sure window appears on top
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(self.root.attributes, '-topmost', False)
        
        # Center window
        self.root.update_idletasks()
        width = 800
        height = 700
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Ensure window is visible
        self.root.deiconify()
    
    def create_widgets(self):
        """Create GUI widgets"""
        # Header frame
        header_frame = tk.Frame(self.root, bg="#667eea", height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="🤖 منصة التوجيه التعليمي والمهني",
            font=("Arial", 18, "bold"),
            bg="#667eea",
            fg="white"
        )
        title_label.pack(pady=10)
        
        # Subtitle
        subtitle_label = tk.Label(
            header_frame,
            text="AI-powered Education & Career Guidance",
            font=("Arial", 10),
            bg="#667eea",
            fg="white"
        )
        subtitle_label.pack()
        
        # Language toggle frame
        lang_frame = tk.Frame(header_frame, bg="#667eea")
        lang_frame.pack(pady=5)
        
        self.lang_var = tk.StringVar(value="ar")
        lang_ar_btn = tk.Radiobutton(
            lang_frame,
            text="العربية",
            variable=self.lang_var,
            value="ar",
            command=self.change_language,
            bg="#667eea",
            fg="white",
            selectcolor="#764ba2",
            activebackground="#764ba2",
            font=("Arial", 10, "bold")
        )
        lang_ar_btn.pack(side=tk.LEFT, padx=5)
        
        lang_en_btn = tk.Radiobutton(
            lang_frame,
            text="English",
            variable=self.lang_var,
            value="en",
            command=self.change_language,
            bg="#667eea",
            fg="white",
            selectcolor="#764ba2",
            activebackground="#764ba2",
            font=("Arial", 10, "bold")
        )
        lang_en_btn.pack(side=tk.LEFT, padx=5)
        
        # Chat display area
        chat_frame = tk.Frame(self.root, bg="white")
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Chat text area with scrollbar
        scrollbar = tk.Scrollbar(chat_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            yscrollcommand=scrollbar.set,
            font=("Arial", 11),
            bg="#f5f7fa",
            fg="#333",
            padx=15,
            pady=10,
            state=tk.DISABLED,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.chat_display.yview)
        
        # Configure tags for message styling
        self.chat_display.tag_config("bot", foreground="#667eea", font=("Arial", 11, "bold"))
        self.chat_display.tag_config("user", foreground="#764ba2", font=("Arial", 11, "bold"))
        self.chat_display.tag_config("time", foreground="#999", font=("Arial", 8))
        self.chat_display.tag_config("message", foreground="#333", font=("Arial", 11))
        
        # Input frame
        input_frame = tk.Frame(self.root, bg="#f0f0f0")
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Quick action buttons
        quick_frame = tk.Frame(input_frame, bg="#f0f0f0")
        quick_frame.pack(fill=tk.X, pady=(0, 10))
        
        quick_buttons = [
            ("تعلم البرمجة", "Learn Programming", "كيف يمكنني تعلم البرمجة؟"),
            ("خطة دراسية", "Study Plan", "أنشئ لي خطة دراسية"),
            ("توصيات", "Recommendations", "أعطني توصيات تعليمية")
        ]
        
        self.quick_buttons = []
        for ar_text, en_text, message in quick_buttons:
            btn = tk.Button(
                quick_frame,
                text=ar_text,
                command=lambda m=message: self.send_quick_message(m),
                bg="#e8e8e8",
                fg="#667eea",
                font=("Arial", 9),
                relief=tk.FLAT,
                padx=15,
                pady=5,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=5)
            self.quick_buttons.append((btn, ar_text, en_text))
        
        # Input area
        input_inner_frame = tk.Frame(input_frame, bg="white", relief=tk.SOLID, borderwidth=1)
        input_inner_frame.pack(fill=tk.X)
        
        self.message_entry = tk.Entry(
            input_inner_frame,
            font=("Arial", 11),
            relief=tk.FLAT,
            borderwidth=0,
            bg="white",
            fg="#999"
        )
        self.message_entry.insert(0, "اكتب رسالتك هنا...")
        self.message_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.message_entry.bind("<FocusIn>", self.on_entry_focus_in)
        self.message_entry.bind("<FocusOut>", self.on_entry_focus_out)
        self.message_entry.bind("<Return>", lambda e: self.send_message())
        
        self.send_button = tk.Button(
            input_inner_frame,
            text="إرسال",
            command=self.send_message,
            bg="#667eea",
            fg="white",
            font=("Arial", 11, "bold"),
            relief=tk.FLAT,
            padx=25,
            pady=10,
            cursor="hand2"
        )
        self.send_button.pack(side=tk.RIGHT, padx=5, pady=5)
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="جاهز...",
            bg="#667eea",
            fg="white",
            font=("Arial", 9),
            anchor=tk.W,
            padx=10,
            pady=5
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def change_language(self):
        """Change interface language"""
        self.current_language = self.lang_var.get()
        
        # Update quick buttons
        for btn, ar_text, en_text in self.quick_buttons:
            btn.config(text=ar_text if self.current_language == "ar" else en_text)
        
        # Update send button
        self.send_button.config(text="إرسال" if self.current_language == "ar" else "Send")
        
        # Update placeholder if entry is empty
        if not self.message_entry.get().strip() or self.message_entry.get() in ["اكتب رسالتك هنا...", "Type your message here..."]:
            placeholder = "اكتب رسالتك هنا..." if self.current_language == "ar" else "Type your message here..."
            self.message_entry.delete(0, tk.END)
            self.message_entry.insert(0, placeholder)
            self.message_entry.config(fg="#999")
        
        # Update status
        self.update_status("جاهز..." if self.current_language == "ar" else "Ready...")
    
    def on_entry_focus_in(self, event):
        """Handle focus in event for entry"""
        if self.message_entry.get() == "اكتب رسالتك هنا..." or self.message_entry.get() == "Type your message here...":
            self.message_entry.delete(0, tk.END)
            self.message_entry.config(fg="#333")
    
    def on_entry_focus_out(self, event):
        """Handle focus out event for entry"""
        if not self.message_entry.get().strip():
            placeholder = "اكتب رسالتك هنا..." if self.current_language == "ar" else "Type your message here..."
            self.message_entry.insert(0, placeholder)
            self.message_entry.config(fg="#999")
    
    def update_status(self, message):
        """Update status bar"""
        self.status_bar.config(text=message)
    
    def add_message(self, text, sender="bot"):
        """Add message to chat display"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Get current time
        time_str = datetime.now().strftime("%H:%M")
        
        # Add message
        if sender == "bot":
            self.chat_display.insert(tk.END, "🤖 المساعد: ", "bot")
        else:
            self.chat_display.insert(tk.END, "👤 أنت: ", "user")
        
        self.chat_display.insert(tk.END, f"{text}\n", "message")
        self.chat_display.insert(tk.END, f"  [{time_str}]\n\n", "time")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def start_conversation(self):
        """Start a new conversation"""
        def start():
            try:
                self.update_status("جاري بدء المحادثة..." if self.current_language == "ar" else "Starting conversation...")
                response = requests.post(
                    f"{self.api_url}/api/conversation/start",
                    json={"language": self.current_language},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        self.conversation_id = data["data"]["conversation_id"]
                        welcome_msg = data["data"]["response"]
                        self.add_message(welcome_msg, "bot")
                        self.update_status("جاهز..." if self.current_language == "ar" else "Ready...")
                    else:
                        self.show_error(data.get("error", "Unknown error"))
                else:
                    self.show_error(f"HTTP {response.status_code}")
            except requests.exceptions.RequestException as e:
                self.show_error(f"Connection error: {str(e)}")
        
        threading.Thread(target=start, daemon=True).start()
    
    def send_message(self):
        """Send a message"""
        message = self.message_entry.get().strip()
        # Ignore placeholder text
        if not message or message in ["اكتب رسالتك هنا...", "Type your message here..."]:
            return
        
        if not self.conversation_id:
            self.start_conversation()
            self.root.after(1000, lambda: self.send_message())
            return
        
        # Add user message to display
        self.add_message(message, "user")
        self.message_entry.delete(0, tk.END)
        
        # Send message in background
        def send():
            try:
                self.update_status("جاري الإرسال..." if self.current_language == "ar" else "Sending...")
                response = requests.post(
                    f"{self.api_url}/api/conversation/message",
                    json={
                        "conversation_id": self.conversation_id,
                        "message": message
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get("success"):
                        bot_response = data["data"]["response"]
                        self.add_message(bot_response, "bot")
                        self.update_status("جاهز..." if self.current_language == "ar" else "Ready...")
                    else:
                        self.show_error(data.get("error", "Unknown error"))
                else:
                    self.show_error(f"HTTP {response.status_code}")
            except requests.exceptions.RequestException as e:
                self.show_error(f"Connection error: {str(e)}")
        
        threading.Thread(target=send, daemon=True).start()
    
    def send_quick_message(self, message):
        """Send a quick message"""
        self.message_entry.delete(0, tk.END)
        self.message_entry.insert(0, message)
        self.send_message()
    
    def show_error(self, error_msg):
        """Show error message"""
        self.update_status("خطأ: " + error_msg if self.current_language == "ar" else "Error: " + error_msg)
    

def main():
    """Main function to run the GUI"""
    root = tk.Tk()
    app = ChatGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()

