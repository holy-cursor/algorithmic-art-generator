#!/usr/bin/env python3
"""
Deployment script for Algorithmic Art Generator
Supports local development and production deployment
"""

import os
import sys
import subprocess
import argparse

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def run_development():
    """Run in development mode"""
    print("🚀 Starting development server...")
    print("The app will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    try:
        subprocess.run([sys.executable, "app.py"])
    except KeyboardInterrupt:
        print("\n👋 Server stopped!")

def run_production():
    """Run in production mode"""
    print("🚀 Starting production server...")
    try:
        # Try to install gunicorn if not available
        subprocess.check_call([sys.executable, "-m", "pip", "install", "gunicorn"])
        subprocess.run(["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"])
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Gunicorn not available. Falling back to Flask development server...")
        print("⚠️  Note: This is not recommended for production!")
        run_development()

def main():
    parser = argparse.ArgumentParser(description="Algorithmic Art Generator Deployment")
    parser.add_argument("--mode", choices=["dev", "prod", "install"], default="dev",
                       help="Deployment mode: dev (development), prod (production), install (install only)")
    
    args = parser.parse_args()
    
    if args.mode == "install":
        install_dependencies()
    elif args.mode == "dev":
        if install_dependencies():
            run_development()
    elif args.mode == "prod":
        if install_dependencies():
            run_production()

if __name__ == "__main__":
    main()
