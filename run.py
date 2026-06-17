#!/usr/bin/env python3
"""
Universal Flask application runner for Interview Tool
Works on Windows, Mac, and Linux with SQLite database
"""

import os
import sys
import platform
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

# Backend path will be added dynamically later to avoid import conflicts

def get_server():
    """Get the appropriate server for the platform"""
    try:
        # Try waitress first (good for Windows and production)
        from waitress import serve
        return 'waitress', serve
    except ImportError:
        # Fall back to Flask development server
        return 'flask', None

def main():
    """Main function to run the Flask app"""

    print(f"🚀 Starting Interview Tool on {platform.system()}...")

    # Set environment variables
    os.environ.setdefault('FLASK_ENV', 'development')
    os.environ.setdefault('FLASK_DEBUG', '1')

    # Import and create Flask app
    # Use importlib to avoid conflict between app.py and app/ directory
    import importlib.util

    try:
        # Load the app.py module directly
        backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
        app_py_path = os.path.join(backend_dir, 'app.py')

        spec = importlib.util.spec_from_file_location("app_module", app_py_path)
        app_module = importlib.util.module_from_spec(spec)

        # Add backend to sys.path for imports within app.py
        sys.path.insert(0, backend_dir)

        spec.loader.exec_module(app_module)
        create_app = app_module.create_app

        app = create_app()
        print("✓ Flask app created successfully")

    except Exception as e:
        print(f"❌ Failed to import create_app: {e}")
        print("💡 Checking backend structure...")
        print(f"   backend dir: {backend_dir}")
        print(f"   backend exists: {os.path.exists(backend_dir)}")
        print(f"   app.py exists: {os.path.exists(app_py_path)}")
        sys.exit(1)

    # Configure app
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Initialize database
    print("📊 Initializing database...")
    try:
        from config.database_sqlite import init_db
        init_db()
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        print("💡 Trying to continue anyway...")

    # Create necessary directories
    directories = ['uploads', 'recordings', 'media', 'media/video', 'media/audio']
    for directory in directories:
        dir_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), directory)
        os.makedirs(dir_path, exist_ok=True)
        print(f"✓ Directory ready: {dir_path}")

    # Server configuration
    host = '127.0.0.1'
    port = int(os.environ.get('PORT', 5002))

    print(f"\n📍 Server running at: http://{host}:{port}")
    print(f"💾 Database location: {os.path.abspath('interview_tool.db')}")
    print(f"🖥️  Platform: {platform.system()}")
    print("\n✨ Application ready! Press Ctrl+C to stop.\n")

    # Get appropriate server
    server_type, server_func = get_server()
    print(f"🔧 Using {server_type} server...")

    try:
        if server_type == 'waitress':
            # Use waitress (Windows-friendly)
            server_func(app, host=host, port=port, threads=6)
        else:
            # Use Flask development server (cross-platform)
            app.run(host=host, port=port, debug=True, threaded=True)

    except KeyboardInterrupt:
        print("\n\n👋 Shutting down gracefully...")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("💡 Make sure all dependencies are installed")
        sys.exit(1)

if __name__ == '__main__':
    main()