#!/usr/bin/env python3
"""
Advanced Algorithmic Art Generator - Web Application
Run this script to start the web server
"""

import os
import sys
import webbrowser
from app import app

def main():
    print("🎨 Advanced Algorithmic Art Generator")
    print("=" * 50)
    print("Starting web server...")
    print("The application will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Try to open browser automatically
    try:
        webbrowser.open('http://localhost:5000')
        print("🌐 Opening browser automatically...")
    except:
        print("💡 Please open http://localhost:5000 in your browser")
    
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()
