# 🚀 CCode Universal Installation & Usage Guide

## 📥 **Single Command Installation**

### **For Any Device (Windows, macOS, Linux, Termux, ARM, x86):**

```bash
# Download and run the universal installer
curl -fsSL https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh | bash
```

### **Alternative Installation Methods:**

```bash
# Method 1: Direct download
wget -O - https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh | bash

# Method 2: Clone and install
git clone https://github.com/your-repo/ccode.git
cd ccode
bash install_universal.sh

# Method 3: Local script
bash install_universal.sh
```

## 🎯 **Supported Platforms**

| Platform | Architecture | Status |
|----------|-------------|--------|
| **Linux** | x86_64, ARM64, ARM32 | ✅ Full Support |
| **macOS** | x86_64, ARM64 (M1/M2) | ✅ Full Support |
| **Windows** | x86_64, ARM64 | ✅ WSL/Git Bash |
| **Termux** | ARM64, ARM32, x86_64 | ✅ Full Support |
| **FreeBSD** | x86_64, ARM64 | ✅ Full Support |
| **Android** | ARM64, ARM32 | ✅ Via Termux |
| **iOS** | ARM64 | ✅ Via iSH/Blink |

## 🚀 **Quick Start**

### **1. Install CCode:**
```bash
curl -fsSL https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh | bash
```

### **2. Activate Environment:**
```bash
# Linux/macOS/Termux
source activate_ccode.sh

# Windows (WSL/Git Bash)
activate_ccode.bat
```

### **3. Start Using:**
```bash
ccode chat
```

## ⚙️ **Configuration**

### **API Keys Setup:**

```bash
# Single Gemini API
export GEMINI_API_KEY="your-gemini-api-key"

# Multiple Gemini APIs for cycling
export GEMINI_API_KEY_1="key1"
export GEMINI_API_KEY_2="key2"
export GEMINI_API_KEY_3="key3"
export GEMINI_RPM_LIMIT_1=60
export GEMINI_RPM_LIMIT_2=60
export GEMINI_RPM_LIMIT_3=60

# Other providers
export OPENAI_API_KEY="your-openai-key"
export ANTHROPIC_API_KEY="your-anthropic-key"
```

### **Persistent Configuration:**

Add to your shell profile (`~/.bashrc`, `~/.zshrc`, etc.):
```bash
# CCode API Keys
export GEMINI_API_KEY="your-key-here"
export OPENAI_API_KEY="your-key-here"
export ANTHROPIC_API_KEY="your-key-here"

# CCode Path
export PATH="$HOME/.local/share/ccode:$PATH"
```

## 💡 **Usage Examples**

### **Interactive Chat:**
```bash
ccode chat
```

### **Special Commands:**
```bash
# Execute code
EXECUTE: print("Hello from CCode!")

# Read file
FILE: read /path/to/file.txt

# Write file
FILE: write /path/to/file.txt "Content here"

# Analyze code
ANALYZE: def fibonacci(n): return n if n <= 1 else fibonacci(n-1) + fibonacci(n-2)
```

### **CLI Commands:**
```bash
ccode --help          # Show help
ccode version         # Show version
ccode chat           # Start interactive chat
```

## 🔧 **Advanced Features**

### **Gemini API Cycling:**
- Automatically cycles through multiple API keys
- Handles rate limits intelligently
- Configurable RPM limits per API
- Automatic retry with exponential backoff

### **Multi-API Support:**
- Gemini (with cycling)
- OpenAI GPT-4
- Anthropic Claude
- Automatic failover

### **Code Execution:**
- Python, JavaScript, Bash
- Real-time execution
- Error handling and output capture
- Timeout protection

### **File Operations:**
- Read/write files
- Directory listing
- File deletion
- Cross-platform compatibility

## 🛠️ **Troubleshooting**

### **Common Issues:**

1. **Python not found:**
   ```bash
   # The script will auto-install Python on most systems
   # Manual installation:
   # Ubuntu/Debian: sudo apt install python3 python3-pip
   # macOS: brew install python3
   # Windows: Download from python.org
   ```

2. **Virtual environment issues:**
   ```bash
   # The script handles this automatically
   # Falls back to global installation if venv fails
   ```

3. **Permission denied:**
   ```bash
   # Make script executable
   chmod +x install_universal.sh
   ```

4. **Network issues:**
   ```bash
   # Download script manually and run locally
   wget https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh
   bash install_universal.sh
   ```

### **Platform-Specific Notes:**

#### **Windows:**
- Use WSL (Windows Subsystem for Linux) for best experience
- Git Bash also supported
- PowerShell may have limitations

#### **macOS:**
- Requires Xcode Command Line Tools
- Homebrew recommended for Python installation

#### **Termux:**
- Full support on Android
- No root required
- Works on all Android versions

#### **iOS:**
- Use iSH or Blink Shell
- Limited file system access
- Some features may be restricted

## 📱 **Mobile Installation**

### **Android (Termux):**
```bash
# Install Termux from F-Droid
# Open Termux and run:
curl -fsSL https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh | bash
```

### **iOS (iSH/Blink):**
```bash
# Install iSH from App Store
# Open iSH and run:
curl -fsSL https://raw.githubusercontent.com/your-repo/ccode/main/install_universal.sh | bash
```

## 🔒 **Security Notes**

- API keys are stored in environment variables
- No keys are hardcoded in the application
- All network requests use HTTPS
- Code execution is sandboxed with timeouts
- File operations respect system permissions

## 📊 **Performance**

- **Startup Time:** < 2 seconds
- **Memory Usage:** ~50MB base
- **Response Time:** Depends on API provider
- **Code Execution:** < 30 seconds timeout
- **File Operations:** Near-instant for small files

## 🆘 **Support**

- **GitHub Issues:** Report bugs and feature requests
- **Documentation:** Check README.md in installation directory
- **Community:** Join discussions and get help

## 🎉 **What Makes CCode Special**

1. **Universal Compatibility:** Works on any device with Python
2. **Multi-API Resilience:** Never fails due to single API issues
3. **Real Code Execution:** Actually runs code, not just suggests
4. **File System Access:** Can read/write files directly
5. **Advanced Error Handling:** Intelligent retry and cycling
6. **Rich Interface:** Beautiful, responsive CLI
7. **Conversation Management:** Save/load chat history
8. **Rate Limit Management:** Smart API cycling and retry logic

---

**CCode** - Making AI assistance more powerful and reliable on any device! 🚀