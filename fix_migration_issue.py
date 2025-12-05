#!/usr/bin/env python3
"""
Fix Migration Dependency Issue
This script fixes the migration dependency problem
"""

import os
import sys

def fix_migration_dependency():
    """Fix the migration dependency issue"""
    
    # Path to the problematic migration file
    migration_file = "new_app/migrations/0005_fix_user_field.py"
    
    if not os.path.exists(migration_file):
        print(f"❌ Migration file not found: {migration_file}")
        return False
    
    # Read the current content
    with open(migration_file, 'r') as f:
        content = f.read()
    
    # Fix the dependency
    old_dependency = "('new_app', '0004_add_missing_fields')"
    new_dependency = "('new_app', '0004_simple_fix')"
    
    if old_dependency in content:
        content = content.replace(old_dependency, new_dependency)
        
        # Write the fixed content
        with open(migration_file, 'w') as f:
            f.write(content)
        
        print(f"✅ Fixed migration dependency in {migration_file}")
        print(f"   Changed: {old_dependency} -> {new_dependency}")
        return True
    else:
        print(f"✅ Migration file already has correct dependency")
        return True

def check_migration_files():
    """Check what migration files exist"""
    migrations_dir = "new_app/migrations"
    
    if not os.path.exists(migrations_dir):
        print(f"❌ Migrations directory not found: {migrations_dir}")
        return
    
    print("📁 Available migration files:")
    for file in os.listdir(migrations_dir):
        if file.endswith('.py') and file != '__init__.py':
            print(f"   - {file}")

def main():
    """Main function"""
    print("🔧 Fixing Migration Dependency Issue")
    print("=" * 50)
    
    # Check current migration files
    check_migration_files()
    
    print("\n🔧 Fixing dependency...")
    if fix_migration_dependency():
        print("\n✅ Migration dependency fixed!")
        print("\n🚀 Next steps:")
        print("   1. Run: python manage.py migrate")
        print("   2. Run: python manage.py runserver")
        print("   3. Test the system")
    else:
        print("\n❌ Failed to fix migration dependency")
    
    return True

if __name__ == "__main__":
    main()
