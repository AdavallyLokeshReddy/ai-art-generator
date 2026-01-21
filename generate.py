#!/usr/bin/env python3
"""
AI Art Generator - Main Entry Point
This script sets up the project and provides utilities for the AI art generation system.
"""

import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)

def install_requirements():
    """Install required packages"""
    requirements_file = Path(__file__).parent / 'requirements.txt'
    if not requirements_file.exists():
        print("Error: requirements.txt not found")
        return False
    
    try:
        print("Installing dependencies...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)])
        return True
    except subprocess.CalledProcessError:
        print("Error: Failed to install dependencies")
        return False

def run_backend():
    """Run the Flask backend server"""
    backend_path = Path(__file__).parent / 'backend' / 'app.py'
    try:
        print("Starting backend server...")
        subprocess.call([sys.executable, str(backend_path)])
    except KeyboardInterrupt:
        print("\nBackend server stopped")

def main():
    """Main entry point"""
    print("=" * 50)
    print("AI Art Generator")
    print("=" * 50)
    
    check_python_version()
    print("✓ Python version OK")
    
    if not install_requirements():
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("Setup complete!")
    print("=" * 50)
    print("\nStarting the AI Art Generator...")
    print("Backend will run on: http://localhost:5000")
    print("Frontend: Open frontend/index.html in a web browser")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 50 + "\n")
    
    run_backend()

if __name__ == '__main__':
    main()
