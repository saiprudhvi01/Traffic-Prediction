#!/usr/bin/env python3
"""
Django Setup Test Script
This script tests the basic Django configuration and identifies common issues
"""

import os
import sys
import django
from pathlib import Path

def test_django_setup():
    """Test Django setup and configuration"""
    print("🚀 Testing Django Setup...")
    print("=" * 50)
    
    try:
        # Add the project directory to Python path
        project_dir = Path(__file__).resolve().parent
        sys.path.insert(0, str(project_dir))
        
        # Set Django settings module
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project2.settings')
        
        print("✅ Python path configured")
        print("✅ Django settings module set")
        
        # Setup Django
        django.setup()
        print("✅ Django setup completed successfully")
        
        # Test imports
        try:
            from new_app.models import AccidentPrediction, WeatherData
            print("✅ Models imported successfully")
            
            # Test basic model operations
            print(f"✅ AccidentPrediction model: {AccidentPrediction}")
            print(f"✅ WeatherData model: {WeatherData}")
            
        except ImportError as e:
            print(f"❌ Model import failed: {e}")
            return False
            
        # Test views import
        try:
            from new_app import views
            print("✅ Views imported successfully")
        except ImportError as e:
            print(f"❌ Views import failed: {e}")
            return False
            
        # Test URLs import
        try:
            from new_app import urls
            print("✅ URLs imported successfully")
        except ImportError as e:
            print(f"❌ URLs import failed: {e}")
            return False
            
        print("\n🎉 All Django components working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Django setup failed: {e}")
        print(f"Error type: {type(e).__name__}")
        return False

def test_weather_api():
    """Test weather API functionality"""
    print("\n🌤️ Testing Weather API...")
    print("=" * 30)
    
    try:
        import requests
        
        # Test a simple API call
        test_url = "https://api.open-meteo.com/v1/forecast?latitude=12.9716&longitude=77.5946&current=temperature_2m"
        response = requests.get(test_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ Weather API accessible")
            data = response.json()
            if 'current' in data:
                print("✅ Weather API returning valid data")
                return True
            else:
                print("⚠️ Weather API response format unexpected")
                return False
        else:
            print(f"❌ Weather API returned status code: {response.status_code}")
            return False
            
    except ImportError:
        print("❌ Requests library not installed")
        return False
    except Exception as e:
        print(f"❌ Weather API test failed: {e}")
        return False

def check_file_structure():
    """Check if all required files exist"""
    print("\n📁 Checking File Structure...")
    print("=" * 30)
    
    required_files = [
        'project2/settings.py',
        'project2/urls.py',
        'new_app/__init__.py',
        'new_app/models.py',
        'new_app/views.py',
        'new_app/urls.py',
        'new_app/admin.py',
        'manage.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - MISSING")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️ Missing files: {len(missing_files)}")
        return False
    else:
        print("\n✅ All required files present")
        return True

def main():
    """Main test function"""
    print("🔍 Django Project Setup Test")
    print("=" * 50)
    
    # Check file structure
    files_ok = check_file_structure()
    
    if not files_ok:
        print("\n❌ File structure issues detected. Please fix missing files first.")
        return
    
    # Test Django setup
    django_ok = test_django_setup()
    
    # Test weather API
    weather_ok = test_weather_api()
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    print(f"File Structure: {'✅ PASS' if files_ok else '❌ FAIL'}")
    print(f"Django Setup: {'✅ PASS' if django_ok else '❌ FAIL'}")
    print(f"Weather API: {'✅ PASS' if weather_ok else '❌ FAIL'}")
    
    if all([files_ok, django_ok, weather_ok]):
        print("\n🎉 All tests passed! Your Django project is ready to run.")
        print("\nTo start the server, run:")
        print("python manage.py runserver")
    else:
        print("\n⚠️ Some tests failed. Please fix the issues above.")
        
        if not django_ok:
            print("\n💡 Django Setup Issues:")
            print("1. Check if 'new_app' is correctly listed in INSTALLED_APPS")
            print("2. Verify all model imports are correct")
            print("3. Check for syntax errors in Python files")
        
        if not weather_ok:
            print("\n💡 Weather API Issues:")
            print("1. Install requests: pip install requests")
            print("2. Check internet connectivity")
            print("3. Verify API endpoint is accessible")

if __name__ == "__main__":
    main()
