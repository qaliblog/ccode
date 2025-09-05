#!/bin/bash

# CCode Installation Script

set -e

echo "🚀 Installing CCode - Enhanced AI Agent"
echo "========================================"

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.8 or higher is required. Found: $python_version"
    exit 1
fi

echo "✅ Python version check passed: $python_version"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv ccode_env
source ccode_env/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Install CCode in development mode
echo "🔧 Installing CCode..."
pip install -e .

# Create config directory
echo "⚙️ Setting up configuration..."
mkdir -p ~/.ccode

# Create sample config
cat > ~/.ccode/config.yaml << EOF
# CCode Configuration
default_provider: "gemini"
max_context_length: 8192
output_format: "markdown"
theme: "cursor"

gemini:
  cycle_on_rpm_limit: true
  retry_delay: 60
  max_retries: 3
  apis: []
    # Add your Gemini API keys here:
    # - name: "gemini-1"
    #   api_key: "your-api-key-here"
    #   rpm_limit: 60
    #   enabled: true

openai:
  # name: "openai"
  # api_key: "your-openai-api-key"
  # model: "gpt-4"
  # rpm_limit: 500
  # enabled: true

anthropic:
  # name: "anthropic"
  # api_key: "your-anthropic-api-key"
  # model: "claude-3-sonnet-20240229"
  # rpm_limit: 50
  # enabled: true
EOF

# Create activation script
cat > activate_ccode.sh << EOF
#!/bin/bash
# CCode Activation Script
source ccode_env/bin/activate
echo "🚀 CCode activated! Run 'ccode chat' to start."
EOF

chmod +x activate_ccode.sh

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Activate the environment: source activate_ccode.sh"
echo "2. Configure API keys: ccode setup"
echo "3. Start chatting: ccode chat"
echo ""
echo "💡 You can also set environment variables:"
echo "   export GEMINI_API_KEY='your-key-here'"
echo "   export OPENAI_API_KEY='your-key-here'"
echo "   export ANTHROPIC_API_KEY='your-key-here'"
echo ""
echo "🔧 For multiple Gemini APIs (cycling):"
echo "   export GEMINI_API_KEY_1='key1'"
echo "   export GEMINI_API_KEY_2='key2'"
echo "   export GEMINI_RPM_LIMIT_1=60"
echo "   export GEMINI_RPM_LIMIT_2=60"
echo ""
echo "Happy coding with CCode! 🚀"