"""
Run the Chat GUI Application
"""

import tkinter as tk
from src.gui.chat_gui import ChatGUI
import threading
from src.api.app import create_app
from src.config import settings

def run_api_server():
    """Run the API server in background"""
    import logging
    # Suppress Flask warnings (but keep errors visible)
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    app = create_app()
    app.run(host=settings.HOST, port=settings.PORT, debug=False, use_reloader=False)

def main():
    """Main function"""
    # Start API server in background thread
    print("Starting API server...")
    api_thread = threading.Thread(target=run_api_server, daemon=True)
    api_thread.start()
    
    # Wait a bit for server to start
    import time
    time.sleep(3)  # Give more time for server to start
    
    # Start GUI
    print("Opening GUI window...")
    try:
        root = tk.Tk()
        app = ChatGUI(root)
        print("GUI window opened successfully!")
        root.mainloop()
    except Exception as e:
        print(f"Error opening GUI: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

