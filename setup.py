#!/usr/bin/env python3
"""
Universal setup script for Interview Tool
Works on Windows, Mac, and Linux
"""

import os
import sys
import platform
import subprocess
import sqlite3

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        if isinstance(command, list):
            result = subprocess.run(command, check=True, capture_output=True, text=True)
        else:
            result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✓ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ {description} failed: {e}")
        if e.stdout:
            print(f"stdout: {e.stdout}")
        if e.stderr:
            print(f"stderr: {e.stderr}")
        return False

def setup_database():
    """Setup SQLite database"""
    print("🗄️  Setting up database...")

    # Remove existing database if it exists
    db_path = "interview_tool.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"✓ Removed existing database")

    # Import database from SQL file
    try:
        with open("database-import.sql", "r", encoding="utf-8") as f:
            sql_content = f.read()

        conn = sqlite3.connect(db_path)
        conn.executescript(sql_content)
        conn.close()

        print(f"✓ Database created successfully at {os.path.abspath(db_path)}")
        return True
    except Exception as e:
        print(f"✗ Database setup failed: {e}")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("🚀 Interview Tool - Universal Setup")
    print(f"🖥️  Platform: {platform.system()} {platform.release()}")
    print(f"🐍 Python: {sys.version}")
    print("=" * 60)

    # Check if we're in a virtual environment
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

    if not in_venv:
        print("⚠️  Warning: Not in a virtual environment")
        print("💡 Consider creating one with: python -m venv venv")
        print("💡 Then activate it:")
        if platform.system() == "Windows":
            print("   Windows: venv\\Scripts\\activate.bat")
        else:
            print("   Mac/Linux: source venv/bin/activate")
        print()

    # Install basic dependencies
    basic_deps = [
        "flask",
        "flask-cors",
        "werkzeug",
        "python-dotenv"
    ]

    # Try to install waitress for better Windows support
    try:
        import waitress
        print("✓ waitress already installed")
    except ImportError:
        print("📦 Installing waitress for better Windows support...")
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", "waitress"], check=True)
            print("✓ waitress installed")
        except:
            print("⚠️  waitress installation failed, will use Flask dev server")

    # Check for dependencies
    missing_deps = []
    for dep in basic_deps:
        try:
            __import__(dep.replace('-', '_'))
            print(f"✓ {dep} is available")
        except ImportError:
            missing_deps.append(dep)

    if missing_deps:
        print(f"📦 Installing missing dependencies: {', '.join(missing_deps)}")
        cmd = [sys.executable, "-m", "pip", "install"] + missing_deps
        if not run_command(cmd, "Installing dependencies"):
            print("❌ Failed to install dependencies")
            return False

    # Create necessary directories
    directories = ["uploads", "recordings", "backend/logs"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Directory created: {directory}")

    # Setup database
    if not setup_database():
        print("❌ Database setup failed")
        return False

    # Verify setup
    print("\n🧪 Verifying setup...")
    try:
        # Test database connection
        import sqlite3
        conn = sqlite3.connect("interview_tool.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        conn.close()
        print(f"✓ Database verified - {user_count} users found")
    except Exception as e:
        print(f"✗ Database verification failed: {e}")
        return False

    print("\n" + "=" * 60)
    print("🎉 Setup completed successfully!")
    print("\nTo start the application:")
    print("  python run.py")
    print("\nOr if you have waitress installed:")
    print("  python run.py")
    print(f"\nAccess the application at: http://127.0.0.1:5002")
    print(f"💾 Database location: {os.path.abspath('interview_tool.db')}")

    # Show login credentials
    print("\n🔑 Default login credentials:")
    print("   Email: chandana@example.com")
    print("   Password: (Check the database or create new account)")
    print("=" * 60)

    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)