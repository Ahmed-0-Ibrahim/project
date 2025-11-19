"""
AI-powered Education and Career Guidance Platform
Developed by: LLM Team (Yousef, Rahma, Hania)
"""

import sys
import os
import argparse
from src.api.app import create_app
from src.config import settings

def main():
    """Main function with CLI arguments"""
    parser = argparse.ArgumentParser(
        description='AI-powered Education and Career Guidance Platform',
        epilog='Examples:\n  python main.py              # Run GUI (default)\n  python main.py --mode gui  # Run GUI\n  python main.py --mode api  # Run API server only',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--mode',
        choices=['api', 'gui'],
        default='gui',  # Default to GUI for better user experience
        help='Run mode: api or gui (default: gui)'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'gui':
        # Run GUI mode
        import tkinter as tk
        from src.gui.chat_gui import ChatGUI
        import threading
        
        def run_api_server():
            """Run API server in background"""
            import logging
            # Suppress Flask warnings (but keep errors visible)
            logging.getLogger('werkzeug').setLevel(logging.ERROR)
            app = create_app()
            app.run(host=settings.HOST, port=settings.PORT, debug=False, use_reloader=False)
        
        # Start API server in background
        api_thread = threading.Thread(target=run_api_server, daemon=True)
        api_thread.start()
        
        # Wait for server to start
        import time
        print("Starting API server...")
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
    else:
        # Run API mode (default)
        import logging
        # Suppress Flask warnings
        logging.getLogger('werkzeug').setLevel(logging.ERROR)
        
        print("=" * 50)
        print("AI-powered Education and Career Guidance Platform - API Server")
        print("=" * 50)
        print(f"Server running on: http://{settings.HOST}:{settings.PORT}")
        print(f"API endpoints available at: http://localhost:{settings.PORT}/api/")
        print("Press CTRL+C to stop the server")
        print("=" * 50)
        print()
        
        app = create_app()
        app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)

if __name__ == "__main__":
    main()

