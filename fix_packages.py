#!/usr/bin/env python3
"""
Package Compatibility Fix Script
This script fixes numpy/matplotlib compatibility issues
"""

import subprocess
import sys
import os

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
    except subprocess.CmdProcessError as e:
        print(f"❌ {description} failed with error code {e.returncode}")
        if e.stderr:
            print(f"Error: {e.stderr}")
        return False

def fix_package_compatibility():
    """Fix package compatibility issues"""
    print("🔧 Fixing Package Compatibility Issues")
    print("=" * 50)
    
    # Step 1: Uninstall problematic packages
    print("\n📦 Step 1: Uninstalling problematic packages...")
    packages_to_remove = [
        "numpy", "matplotlib", "seaborn", "pandas", "scikit-learn"
    ]
    
    for package in packages_to_remove:
        try:
            subprocess.run(f"pip uninstall {package} -y", shell=True, check=False)
            print(f"✅ Uninstalled {package}")
        except:
            print(f"⚠️ Could not uninstall {package}")
    
    # Step 2: Install packages in correct order with compatible versions
    print("\n📦 Step 2: Installing packages with compatible versions...")
    
    # Install numpy first (specific version)
    if not run_command("pip install numpy==1.24.3", "Installing numpy 1.24.3"):
        print("⚠️ Numpy installation failed, trying alternative...")
        run_command("pip install numpy", "Installing latest numpy")
    
    # Install other packages
    packages_to_install = [
        "pandas==1.5.3",
        "matplotlib==3.6.3", 
        "seaborn==0.11.2",
        "scikit-learn==1.2.2",
        "joblib==1.2.0",
        "requests==2.28.2",
        "folium==0.14.0",
        "plotly==5.13.1",
        "geopy==2.3.0",
        "Pillow==9.4.0",
        "openpyxl==3.0.10",
        "xlrd==2.0.1"
    ]
    
    for package in packages_to_install:
        if not run_command(f"pip install {package}", f"Installing {package}"):
            print(f"⚠️ Failed to install {package}, continuing...")
    
    # Step 3: Verify installations
    print("\n🔍 Step 3: Verifying package installations...")
    
    try:
        import numpy
        print(f"✅ Numpy version: {numpy.__version__}")
    except ImportError as e:
        print(f"❌ Numpy import failed: {e}")
        return False
    
    try:
        import matplotlib
        print(f"✅ Matplotlib version: {matplotlib.__version__}")
    except ImportError as e:
        print(f"❌ Matplotlib import failed: {e}")
        return False
    
    try:
        import pandas
        print(f"✅ Pandas version: {pandas.__version__}")
    except ImportError as e:
        print(f"❌ Pandas import failed: {e}")
        return False
    
    try:
        import sklearn
        print(f"✅ Scikit-learn version: {sklearn.__version__}")
    except ImportError as e:
        print(f"❌ Scikit-learn import failed: {e}")
        return False
    
    return True

def test_django_imports():
    """Test if Django can import the views without errors"""
    print("\n🧪 Step 4: Testing Django imports...")
    
    try:
        # Test basic imports
        import numpy as np
        print("✅ Numpy imported successfully")
        
        import pandas as pd
        print("✅ Pandas imported successfully")
        
        # Test if we can import the views module
        import sys
        import os
        
        # Add the project directory to Python path
        project_dir = os.path.dirname(os.path.abspath(__file__))
        sys.path.insert(0, project_dir)
        
        # Try to import views
        from new_app import views
        print("✅ Views module imported successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Import test failed: {e}")
        return False

def main():
    """Main function"""
    print("🚗 Traffic Predictor - Package Compatibility Fix")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("manage.py"):
        print("❌ manage.py not found. Please run this script from the project root directory.")
        return
    
    # Fix package compatibility
    if fix_package_compatibility():
        print("\n🎉 Package compatibility issues fixed!")
        
        # Test Django imports
        if test_django_imports():
            print("\n🎉 All imports working correctly!")
            print("\nYou can now try:")
            print("1. python manage.py check")
            print("2. python manage.py makemigrations new_app")
            print("3. python manage.py migrate")
            print("4. python manage.py runserver")
        else:
            print("\n⚠️ Some import issues remain. Please check the errors above.")
    else:
        print("\n❌ Failed to fix package compatibility issues.")
        print("Please try manually installing packages or check your Python environment.")

if __name__ == "__main__":
    main()
