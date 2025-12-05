#!/usr/bin/env python3
"""
Django Project Startup Script
This script helps initialize and start the Django project
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}...")
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"Output: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed with error code {e.returncode}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print("✅ Python version is compatible")
    return True

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing requirements...")
    
    if not os.path.exists("requirements.txt"):
        print("❌ requirements.txt not found")
        return False
    
    return run_command("pip install -r requirements.txt", "Installing requirements")

def setup_database():
    """Setup Django database"""
    print("\n🗄️ Setting up database...")
    
    # Make migrations
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        return False
    
    # Apply migrations
    if not run_command("python manage.py migrate", "Applying migrations"):
        return False
    
    return True

def create_superuser():
    """Create a superuser account"""
    print("\n👤 Creating superuser account...")
    
    # Check if superuser already exists
    try:
        result = subprocess.run("python manage.py shell -c \"from django.contrib.auth.models import User; print('Superuser exists' if User.objects.filter(is_superuser=True).exists() else 'No superuser')\"", 
                              shell=True, capture_output=True, text=True)
        
        if "Superuser exists" in result.stdout:
            print("✅ Superuser already exists")
            return True
    except:
        pass
    
    # Create superuser
    print("Creating new superuser...")
    print("Please enter the following details:")
    
    username = input("Username (default: admin): ").strip() or "admin"
    email = input("Email (default: admin@example.com): ").strip() or "admin@example.com"
    password = input("Password (default: admin123): ").strip() or "admin123"
    
    # Create superuser using Django shell
    create_command = f"""python manage.py shell -c "
from django.contrib.auth.models import User
if not User.objects.filter(username='{username}').exists():
    User.objects.create_superuser('{username}', '{email}', '{password}')
    print('Superuser created successfully')
else:
    print('User already exists')
"
"""
    
    return run_command(create_command, "Creating superuser")

def collect_static():
    """Collect static files"""
    print("\n📁 Collecting static files...")
    return run_command("python manage.py collectstatic --noinput", "Collecting static files")

def start_server():
    """Start Django development server"""
    print("\n🚀 Starting Django development server...")
    print("The server will be available at: http://127.0.0.1:8000/")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run("python manage.py runserver", shell=True, check=True)
    except KeyboardInterrupt:
        print("\n\n⏹️ Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main startup function"""
    print("🚗 Traffic Predictor - Project Startup")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("manage.py"):
        print("❌ manage.py not found. Please run this script from the project root directory.")
        return
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install requirements
    if not install_requirements():
        print("⚠️ Some packages may not have installed correctly. Continuing...")
    
    # Setup database
    if not setup_database():
        print("❌ Database setup failed")
        return
    
    # Create superuser
    if not create_superuser():
        print("⚠️ Superuser creation failed. You can create one manually later.")
    
    # Collect static files
    if not collect_static():
        print("⚠️ Static file collection failed")
    
    print("\n🎉 Project setup completed successfully!")
    print("\nYou can now:")
    print("1. Start the server: python manage.py runserver")
    print("2. Access the admin panel: http://127.0.0.1:8000/admin/")
    print("3. View the main site: http://127.0.0.1:8000/")
    
    # Ask if user wants to start server now
    start_now = input("\nWould you like to start the server now? (y/n): ").strip().lower()
    if start_now in ['y', 'yes']:
        start_server()

if __name__ == "__main__":
    main()
