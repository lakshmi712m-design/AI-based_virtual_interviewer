# Interview Tool - Universal Setup Guide

## 🚀 Quick Start (All Platforms)

### Prerequisites
- **Python 3.8+** installed
- **pip** package manager

### One-Command Setup
```bash
# 1. Download/clone the project
# 2. Navigate to project directory
cd interview_tool_test

# 3. Run setup (creates database, installs dependencies)
python setup.py

# 4. Start the application
python run.py
```

Access at: **http://127.0.0.1:5002**

---

## 📋 Detailed Setup Instructions

### Step 1: Python Environment
```bash
# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2: Install Dependencies

**Option A: Full Installation (with AI analysis)**
```bash
# Install all packages including AI/ML dependencies
pip install -r requirements-universal.txt
```

**Option B: Lightweight Installation (basic analysis only)**
```bash
# Install minimal packages for basic functionality
pip install -r requirements-lightweight.txt
```

**Option C: Manual Minimal Installation**
```bash
# Install only core dependencies
pip install flask flask-cors werkzeug python-dotenv waitress bcrypt PyPDF2 pandas numpy requests beautifulsoup4 pillow opencv-python scipy
```

### Step 3: Database Setup
```bash
# Option 1: Automatic setup
python setup.py

# Option 2: Manual database creation
python -c "
import sys
sys.path.append('backend')
from config.database_sqlite import init_db
init_db()
print('Database created!')
"

# Option 3: Import from SQL file
sqlite3 interview_tool.db < database-import.sql
```

### Step 4: Run Application
```bash
# Universal runner (detects platform automatically)
python run.py

# Alternative: Direct Flask
python -c "
import sys
sys.path.append('backend')
from app import create_app
app = create_app()
app.run(host='127.0.0.1', port=5002, debug=True)
"
```

---

## 🗂️ File Structure
```
interview_tool_test/
├── run.py                      # Universal application runner
├── setup.py                    # Universal setup script
├── database-import.sql         # Database schema and sample data
├── requirements-universal.txt  # Cross-platform dependencies
├── interview_tool.db          # SQLite database (auto-created)
├── backend/                   # Python backend code
│   ├── app.py                # Flask application
│   ├── config/               # Database and config
│   └── app/                  # API endpoints
├── frontend/                 # HTML/CSS/JavaScript
├── uploads/                  # Resume uploads (auto-created)
└── recordings/              # Interview recordings (auto-created)
```

---

## 🔧 Platform-Specific Notes

### Windows
- Uses `waitress` server for better performance
- Paths automatically use Windows backslashes
- Works with Command Prompt and PowerShell

### Mac/Linux
- Falls back to Flask dev server if waitress unavailable
- Uses Unix forward slashes
- Works with Terminal and bash

### Database
- **SQLite** database (no server setup required)
- Single file: `interview_tool.db`
- Portable across all platforms
- No MySQL/PostgreSQL needed

---

## 🤖 Analysis Modes

The application supports three levels of interview analysis:

### 1. Full AI Analysis (Best)
- **Requirements**: All dependencies in `requirements-universal.txt`
- **Features**:
  - Real speech-to-text transcription using Whisper
  - Advanced facial emotion analysis using DeepFace
  - Sophisticated answer evaluation using NLP models
  - Detailed behavioral and technical scoring

### 2. Lightweight Analysis (Good)
- **Requirements**: Basic dependencies in `requirements-lightweight.txt`
- **Features**:
  - Basic audio/video file analysis
  - Mock transcription based on response duration
  - Behavioral scoring using file characteristics
  - Text analysis using simple algorithms
  - Still provides detailed feedback and scoring

### 3. Simple Scoring (Fallback)
- **Requirements**: Minimal Flask dependencies only
- **Features**:
  - Basic completion tracking
  - Duration-based scoring
  - Generic feedback based on response patterns

The application automatically detects which dependencies are available and uses the best analysis mode possible.

---

## 🔍 Troubleshooting

### Common Issues

**"Module not found" errors:**
```bash
# Make sure virtual environment is activated
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements-universal.txt
```

**Database errors:**
```bash
# Delete and recreate database
rm interview_tool.db  # (del interview_tool.db on Windows)
python setup.py
```

**Port already in use:**
```bash
# Change port in run.py or set environment variable
export PORT=5003  # (set PORT=5003 on Windows)
python run.py
```

**Permission errors (Windows):**
```batch
# Run Command Prompt as Administrator
# Or check folder permissions
icacls interview_tool_test /grant Everyone:F
```

### Import Database Issues

**❌ Wrong Way:**
```bash
# DON'T DO THIS - .db files are binary
sqlite3 interview_tool.db < interview_tool.db  # ERROR!
```

**✅ Correct Way:**
```bash
# Use the SQL text file instead
sqlite3 interview_tool.db < database-import.sql

# Or copy the .db file directly
cp interview_tool.db /path/to/new/location/
```

---

## 🔑 Default Login
- **Email:** `chandana@example.com`
- **Password:** `password123` (hashed in database)

Or create a new account via the signup page.

---

## 🛠️ Development

### Adding Dependencies
```bash
# Add to requirements-universal.txt
pip install new-package
pip freeze | grep new-package >> requirements-universal.txt
```

### Database Changes
```bash
# Modify backend/config/database_sqlite.py
# Then recreate database:
rm interview_tool.db
python setup.py
```

### Running Tests
```bash
# If pytest is installed
pytest backend/tests/
```

---

## 📦 Production Deployment

### Using Waitress (Recommended)
```bash
# Production server
pip install waitress
waitress-serve --host=0.0.0.0 --port=5002 backend.app:create_app
```

### Using Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements-universal.txt .
RUN pip install -r requirements-universal.txt
COPY . .
CMD ["python", "run.py"]
```

---

## 💡 Tips

1. **Virtual Environment:** Always use one to avoid dependency conflicts
2. **Database Backup:** Copy `interview_tool.db` file to backup data
3. **Logs:** Check console output for detailed error messages
4. **Updates:** Pull latest code and run `python setup.py` again

## ❓ Question Management

The system dynamically loads questions from the database:

- **Roles with Questions**: Interview starts normally with questions from database
- **Roles without Questions**: Shows "No matching questions found for role: [Role Name]. Please select a different role or contact administrator to add questions for this role."
- **Fallback Questions**: Some roles have hardcoded fallback questions for development/demo purposes

To add questions for a new role:
1. Add questions to the database using the admin panel (future feature)
2. Or modify `populate_questions_sqlite.py` to add questions for your specific roles
3. Or add hardcoded fallback questions in `frontend/static/js/dashboard.js` (temporary solution)

---

## 🆘 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Ensure Python 3.8+ is installed
3. Verify virtual environment is activated
4. Check file permissions
5. Review console output for specific error messages