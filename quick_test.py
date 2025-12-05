#!/usr/bin/env python3
"""
Quick Django Test Script
Tests if Django can start without import errors
"""

import os
import sys
import django

def test_django_startup():
    """Test if Django can start without errors"""
    print("🧪 Testing Django Startup...")
    print("=" * 40)
    
    try:
        # Set Django settings module
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project2.settings')
        
        # Setup Django
        django.setup()
        print("✅ Django setup completed successfully!")
        
        # Test importing views
        from new_app import views
        print("✅ Views module imported successfully!")
        
        # Test importing models
        from new_app.models import AccidentPrediction, WeatherData
        print("✅ Models imported successfully!")
        
        # Test importing URLs
        from new_app import urls
        print("✅ URLs module imported successfully!")
        
        print("\n🎉 All Django components working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Django startup failed: {e}")
        print(f"Error type: {type(e).__name__}")
        return False

def main():
    """Main test function"""
    print("🚗 Traffic Predictor - Quick Django Test")
    print("=" * 50)
    
    if test_django_startup():
        print("\n🎯 Django is ready! You can now:")
        print("1. python manage.py check")
        print("2. python manage.py makemigrations new_app")
        print("3. python manage.py migrate")
        print("4. python manage.py runserver")
    else:
        print("\n⚠️ Django startup failed. Please check the errors above.")

if __name__ == "__main__":
    main()
