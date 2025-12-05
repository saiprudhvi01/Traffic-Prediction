#!/usr/bin/env python3
"""
🛑 AI for Road Safety: Accident Hotspot Predictor
Run script for the new AI-powered system
"""

import os
import sys
import subprocess

def run_command(command, description):
    """Run a command and show output"""
    print(f"\n🔧 {description}")
    print(f"Running: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ SUCCESS")
            if result.stdout:
                print("Output:", result.stdout.strip())
            return True
        else:
            print("❌ FAILED")
            if result.stderr:
                print("Error:", result.stderr.strip())
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

def main():
    """Main function to run the AI Road Safety system"""
    print("🛑 AI for Road Safety: Accident Hotspot Predictor")
    print("=" * 60)
    print("🚀 Advanced AI-Powered Road Safety Analysis System")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("manage.py"):
        print("❌ Error: manage.py not found. Please run this script from the project root directory.")
        return 1
    
    print("📍 Current directory:", os.getcwd())
    
    # Step 1: Apply the simple migration
    print("\n📋 Step 1: Applying database migration")
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("⚠️  Migration failed, but continuing...")
    
    # Step 2: Check Django system
    print("\n🔍 Step 2: Checking Django system")
    if not run_command("python manage.py check", "Django system check"):
        print("❌ Django check failed. Please fix the issues.")
        return 1
    
    # Step 3: Collect static files
    print("\n📁 Step 3: Collecting static files")
    run_command("python manage.py collectstatic --noinput", "Collecting static files")
    
    # Step 4: Test the AI predictor
    print("\n🤖 Step 4: Testing AI Predictor")
    try:
        from new_app.accident_predictor import predictor
        print("✅ AI Predictor loaded successfully")
        
        # Test prediction with Delhi coordinates
        print("\n🧪 Testing AI prediction with Delhi coordinates (28.7041, 77.1025)")
        test_result = predictor.predict_accident_risk(28.7041, 77.1025, vehicles=10, road_type=2)
        print(f"✅ Test prediction successful! Risk Score: {test_result['total_risk']}")
        
    except Exception as e:
        print(f"⚠️  AI Predictor test failed: {e}")
    
    # Step 5: Start the server
    print("\n🚀 Step 5: Starting AI Road Safety System")
    print("✅ System is ready! Starting server...")
    print("🌐 Access the application at: http://127.0.0.1:8000/")
    print("🤖 AI Dashboard: http://127.0.0.1:8000/dashboard/")
    print("🗺️  Hotspot Map: http://127.0.0.1:8000/map/")
    print("📊 Analytics: http://127.0.0.1:8000/visualizations/")
    
    print("\n💡 Test the AI system with these coordinates:")
    print("   🏙️  Delhi: 28.7041, 77.1025")
    print("   🌊 Mumbai: 19.0760, 72.8777")
    print("   🏛️  Chennai: 13.0827, 80.2707")
    print("   🏙️  Kolkata: 22.5726, 88.3639")
    print("   🏙️  Bengaluru: 12.9716, 77.5946")
    
    print("\n🎯 What you'll get:")
    print("   ✅ Real AI predictions based on coordinates")
    print("   ✅ Weather data from OpenMeteo API")
    print("   ✅ Comprehensive risk analysis")
    print("   ✅ Severity levels (Minor/Moderate/Serious/Fatal)")
    print("   ✅ Risk factor breakdown")
    print("   ✅ 24-hour weather forecast")
    print("   ✅ No more '0 predictions' - real data!")
    
    print("\n⏹️  Press Ctrl+C to stop the server")
    
    # Start the server
    try:
        subprocess.run("python manage.py runserver", shell=True)
    except KeyboardInterrupt:
        print("\n\n👋 AI Road Safety System stopped. Goodbye!")
    
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        sys.exit(1)
