# System Dependencies Installation Guide
## Required System-Level Dependencies for Interview Tool

---

## 🎯 **Overview**
The Interview Tool requires some system-level dependencies that cannot be installed via pip. These must be installed separately on your system.

---

## ☕ **Java Runtime Environment (JRE)**
**Required for:** LanguageTool grammar checking

### **Check if Java is installed:**
```bash
java -version
```

### **Installation Instructions:**

#### **macOS:**
```bash
# Using Homebrew (recommended)
brew install openjdk

# Or download from Oracle
# Visit: https://www.oracle.com/java/technologies/downloads/
```

#### **Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install default-jre
```

#### **CentOS/RHEL/Fedora:**
```bash
# CentOS/RHEL 7
sudo yum install java-1.8.0-openjdk

# Fedora/CentOS 8+
sudo dnf install java-11-openjdk
```

#### **Windows:**
1. Download Java JRE from [Oracle Java Downloads](https://www.oracle.com/java/technologies/downloads/)
2. Run the installer
3. Add Java to PATH environment variable

---

## 🎬 **FFmpeg**
**Required for:** Video/audio file processing

### **Check if FFmpeg is installed:**
```bash
ffmpeg -version
```

### **Installation Instructions:**

#### **macOS:**
```bash
# Using Homebrew (recommended)
brew install ffmpeg
```

#### **Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

#### **CentOS/RHEL/Fedora:**
```bash
# Enable RPM Fusion repository first
sudo dnf install ffmpeg
```

#### **Windows:**
1. Download from [FFmpeg.org](https://ffmpeg.org/download.html)
2. Extract to folder (e.g., `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to PATH environment variable

---

## 🐍 **Python Dependencies**
**After installing system dependencies, install Python packages:**

```bash
# For full AI functionality
pip install -r requirements.txt

# OR for cross-platform compatibility
pip install -r requirements-universal.txt

# OR for lightweight version (no AI)
pip install -r requirements-lightweight.txt
```

---

## 🔧 **Troubleshooting**

### **Java Issues:**
```bash
# Error: "java command not found" or "Java version error"
# Solution: Install Java JRE 8 or higher

# Check Java installation
which java
java -version

# If not found, install using instructions above
```

### **FFmpeg Issues:**
```bash
# Error: "ffmpeg command not found"
# Solution: Install FFmpeg

# Check FFmpeg installation
which ffmpeg
ffmpeg -version

# If not found, install using instructions above
```

### **LanguageTool Fallback:**
If Java is not available, the system automatically falls back to basic grammar checking without LanguageTool. The application will still work but with reduced grammar analysis capability.

---

## 📋 **Verification Commands**

Run these commands to verify all dependencies are installed correctly:

```bash
# Check Python
python3 --version

# Check Java
java -version

# Check FFmpeg
ffmpeg -version

# Check pip packages
pip list | grep -E "(whisper|deepface|sentence-transformers|librosa)"
```

---

## 🚀 **Quick Setup Script**

### **For macOS (with Homebrew):**
```bash
#!/bin/bash
# Install system dependencies
brew install openjdk ffmpeg

# Install Python dependencies
pip3 install -r requirements-universal.txt

echo "Setup complete! Run 'python3 app.py' to start the application."
```

### **For Ubuntu/Debian:**
```bash
#!/bin/bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y default-jre ffmpeg python3-pip

# Install Python dependencies
pip3 install -r requirements-universal.txt

echo "Setup complete! Run 'python3 app.py' to start the application."
```

---

*Follow this guide to ensure all dependencies are properly installed for the AI Interview Tool!*