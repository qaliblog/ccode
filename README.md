# CCode - Enhanced AI Agent CLI

🚀 **CCode** is a powerful CLI agent that surpasses standard AI assistants with multi-API support, Gemini cycling, and advanced capabilities.

## ✨ Features

### 🔄 Multi-API Support with Cycling
- **Gemini API Cycling**: Automatically cycles through multiple Gemini API keys when rate limits are hit
- **OpenAI Integration**: Full OpenAI API support with GPT-4
- **Anthropic Claude**: Complete Anthropic API integration
- **Automatic Failover**: Seamlessly switches between providers

### 🎯 Advanced Capabilities
- **Code Execution**: Execute Python, JavaScript, Bash, and more
- **File Operations**: Read, write, list, and delete files
- **System Integration**: Run system commands and interact with the environment
- **Real-time Streaming**: Stream responses for better user experience
- **Rich Formatting**: Beautiful CLI with syntax highlighting and markdown support

### 🛡️ Robust Error Handling
- **Rate Limit Management**: Intelligent RPM tracking and cycling
- **Retry Logic**: Automatic retries with exponential backoff
- **Error Recovery**: Graceful handling of API failures

## 🚀 Quick Start

### Installation

```bash
# Clone and install
git clone <repository>
cd ccode
chmod +x install.sh
./install.sh

# Activate environment
source activate_ccode.sh

# Setup configuration
ccode setup
```

### Environment Variables (Alternative Setup)

```bash
# Single Gemini API
export GEMINI_API_KEY="your-gemini-api-key"

# Multiple Gemini APIs for cycling
export GEMINI_API_KEY_1="key1"
export GEMINI_API_KEY_2="key2"
export GEMINI_RPM_LIMIT_1=60
export GEMINI_RPM_LIMIT_2=60

# Other providers
export OPENAI_API_KEY="your-openai-key"
export ANTHROPIC_API_KEY="your-anthropic-key"
```

## 📖 Usage

### Interactive Chat
```bash
ccode chat
```

### Commands
```bash
ccode config    # Show configuration
ccode status    # Show API status
ccode setup     # Setup configuration
ccode version   # Show version
```

### Special Commands in Chat
- `/help` - Show help
- `/config` - Show configuration
- `/status` - Show API status
- `/clear` - Clear conversation history
- `/history` - Show conversation history
- `/save <filename>` - Save conversation
- `/load <filename>` - Load conversation

### Advanced Features
- `EXECUTE: <code>` - Execute code
- `FILE: read <path>` - Read file
- `FILE: write <path> <content>` - Write file
- `FILE: list <path>` - List directory
- `ANALYZE: <code>` - Analyze code

## ⚙️ Configuration

Configuration is stored in `~/.ccode/config.yaml`:

```yaml
default_provider: "gemini"
max_context_length: 8192
output_format: "markdown"
theme: "cursor"

gemini:
  cycle_on_rpm_limit: true
  retry_delay: 60
  max_retries: 3
  apis:
    - name: "gemini-1"
      api_key: "your-api-key"
      rpm_limit: 60
      enabled: true

openai:
  name: "openai"
  api_key: "your-openai-key"
  model: "gpt-4"
  rpm_limit: 500
  enabled: true

anthropic:
  name: "anthropic"
  api_key: "your-anthropic-key"
  model: "claude-3-sonnet-20240229"
  rpm_limit: 50
  enabled: true
```

## 🔧 Gemini Cycling

CCode's Gemini cycling feature automatically manages multiple API keys:

1. **Automatic Cycling**: When one API hits rate limits, it automatically switches to the next
2. **RPM Tracking**: Tracks requests per minute for each API
3. **Intelligent Retry**: Waits and retries when all APIs are rate limited
4. **Configurable Limits**: Set custom RPM limits for each API

### Example Setup
```bash
# Set multiple Gemini APIs
export GEMINI_API_KEY_1="key1"
export GEMINI_API_KEY_2="key2"
export GEMINI_API_KEY_3="key3"
export GEMINI_RPM_LIMIT_1=60
export GEMINI_RPM_LIMIT_2=60
export GEMINI_RPM_LIMIT_3=60
```

## 🎨 Features Comparison

| Feature | CCode | Standard AI |
|---------|-------|-------------|
| Multi-API Support | ✅ | ❌ |
| API Cycling | ✅ | ❌ |
| Code Execution | ✅ | ❌ |
| File Operations | ✅ | ❌ |
| Rich CLI | ✅ | ❌ |
| Rate Limit Management | ✅ | ❌ |
| Streaming Responses | ✅ | ❌ |
| Conversation History | ✅ | Limited |

## 🛠️ Development

### Project Structure
```
ccode/
├── __init__.py
├── main.py          # Entry point
├── cli.py           # CLI interface
├── agent.py         # Enhanced agent
├── api_manager.py   # API management
└── config.py        # Configuration
```

### Dependencies
- `typer` - CLI framework
- `rich` - Rich text formatting
- `httpx` - HTTP client
- `pydantic` - Data validation
- `google-generativeai` - Gemini API
- `openai` - OpenAI API
- `anthropic` - Anthropic API
- `tenacity` - Retry logic

## 📝 License

MIT License - see LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 🆘 Support

For support, please open an issue on GitHub or contact the development team.

---

**CCode** - Making AI assistance more powerful and reliable! 🚀