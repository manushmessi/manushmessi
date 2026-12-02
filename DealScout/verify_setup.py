"""
Script to verify the DealScout installation environment.
Run this script to check if all dependencies and configurations are correct.
"""
import sys
import os
import importlib.util

def check_python_version():
    print(f"Checking Python version... {sys.version.split()[0]}")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required.")
        return False
    print("✅ Python version OK")
    return True

def check_dependency(module_name):
    if importlib.util.find_spec(module_name):
        print(f"✅ {module_name} is installed")
        return True
    else:
        print(f"❌ {module_name} is NOT installed")
        return False

def check_django_project():
    if os.path.exists("manage.py"):
        print("✅ manage.py found")
        return True
    else:
        print("❌ manage.py NOT found. Are you in the project root?")
        return False

def main():
    print("--- DealScout Environment Check ---")
    if not check_python_version(): return
    if not check_django_project(): return
    
    dependencies = ["django", "duckduckgo_search", "requests", "pillow"]
    all_deps_ok = all(check_dependency(dep) for dep in dependencies)
    
    if all_deps_ok:
        print("\n🎉 Environment looks good! You can run the project.")
        print("Run: python manage.py runserver")
    else:
        print("\n⚠️  Some dependencies are missing. Run: pip install -r requirements.txt")

if __name__ == "__main__":
    main()
