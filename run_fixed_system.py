#!/usr/bin/env python3
"""
🛑 AI Road Safety: Fixed System Runner
This script fixes the migration issue and runs the system
"""

import os
import sys
import subprocess

def fix_migration_dependency():
    """Fix the migration dependency issue"""
    print("🔧 Fixing migration dependency...")
    
    migration_file = "new_app/migrations/0005_fix_user_field.py"
    
    if os.path.exists(migration_file):
        try:
            with open(migration_file, 'r') as f:
                content = f.read()
            
            # Fix the dependency
            old_dependency = "('new_app', '0004_add_missing_fields')"
            new_dependency = "('new_app', '0004_simple_fix')"
            
            if old_dependency in content:
                content = content.replace(old_dependency, new_dependency)
                
                with open(migration_file, 'w') as f:
                    f.write(content)
                
                print("✅ Migration dependency fixed!")
                return True
            else:
                print("✅ Migration dependency already correct")
                return True
                
        except Exception as e:
            print(f"❌ Error fixing migration: {e}")
            return False
    else:
        print("⚠️  Migration file not found, skipping fix")
        return True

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
    """Main function to run the fixed AI Road Safety system"""
    print("🛑 AI Road Safety: Fixed System Runner")
    print("=" * 60)
    print("🚀 Fixing Migration Issues and Starting System")
    print("=" * 60)
    
    # Check if we're in the right directory
    if not os.path.exists("manage.py"):
        print("❌ Error: manage.py not found. Please run this script from the project root directory.")
        return 1
    
    print("📍 Current directory:", os.getcwd())
    
    # Step 1: Fix migration dependency
    print("\n📋 Step 1: Fixing migration dependency")
    if not fix_migration_dependency():
        print("⚠️  Migration fix failed, but continuing...")
    
    # Step 2: Apply migrations
    print("\n📋 Step 2: Applying database migrations")
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("❌ Migration failed. Please check the error above.")
        return 1
    
    # Step 3: Check Django system
    print("\n🔍 Step 3: Checking Django system")
    if not run_command("python manage.py check", "Django system check"):
        print("❌ Django check failed. Please fix the issues.")
        return 1
    
    # Step 4: Collect static files
    print("\n📁 Step 4: Collecting static files")
    run_command("python manage.py collectstatic --noinput", "Collecting static files")
    
    # Step 5: Test the risk analyzer
    print("\n🤖 Step 5: Testing Risk Area Analyzer")
    try:
        from new_app.risk_analyzer import risk_analyzer
        print("✅ Risk Analyzer loaded successfully")
        
        # Test risk area generation
        print("\n🧪 Testing risk area generation for Delhi coordinates (28.7041, 77.1025)")
        risk_areas = risk_analyzer.generate_dynamic_risk_areas(28.7041, 77.1025, radius_km=25)
        print(f"✅ Generated {len(risk_areas)} risk areas")
        
        # Test safety recommendations
        recommendations = risk_analyzer.get_safety_recommendations(risk_areas)
        print(f"✅ Generated {len(recommendations)} safety recommendations")
        
        # Test statistics
        stats = risk_analyzer.get_risk_statistics(risk_areas)
        print(f"✅ Risk statistics: {stats['total_areas']} areas, avg risk: {stats['average_risk']}")
        
    except Exception as e:
        print(f"⚠️  Risk Analyzer test failed: {e}")
    
    # Step 6: Start the server
    print("\n🚀 Step 6: Starting AI Road Safety System")
    print("✅ System is ready! Starting server...")
    print("🌐 Access the application at: http://127.0.0.1:8000/")
    print("🤖 AI Dashboard: http://127.0.0.1:8000/dashboard/")
    print("🗺️  Risk Area Analysis: http://127.0.0.1:8000/map/")
    print("📊 Analytics: http://127.0.0.1:8000/visualizations/")
    
    print("\n💡 Test the new system with these coordinates:")
    print("   🏙️  Delhi: 28.7041, 77.1025")
    print("   🌊 Mumbai: 19.0760, 72.8777")
    print("   🏛️  Chennai: 13.0827, 80.2707")
    print("   🏙️  Kolkata: 22.5726, 88.3639")
    print("   🏙️  Bengaluru: 12.9716, 77.5946")
    
    print("\n🎯 What's NEW in this version:")
    print("   ✅ NO MAP DEPENDENCY - Pure risk analysis")
    print("   ✅ Dynamic risk area generation around coordinates")
    print("   ✅ Real-time updates every 5 minutes")
    print("   ✅ Safety recommendations and avoidance tips")
    print("   ✅ Beautiful UI with instant chart loading")
    print("   ✅ Risk statistics and area breakdown")
    print("   ✅ No API keys required - completely self-contained")
    print("   ✅ FIXED migration dependency issues")
    
    print("\n🚨 How it works:")
    print("   1. Enter coordinates (or use quick location buttons)")
    print("   2. System generates 8-12 risk areas around coordinates")
    print("   3. Shows risk levels, types, and safety recommendations")
    print("   4. Auto-updates every 5 minutes for real-time data")
    print("   5. No loading states - charts appear instantly")
    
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
