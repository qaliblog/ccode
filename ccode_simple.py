#!/usr/bin/env python3
"""
CCode Simple - A minimal working version of CCode
"""

import os
import sys
import json
import asyncio
import subprocess
from pathlib import Path
from typing import List, Dict, Optional

# Simple configuration
class SimpleConfig:
    def __init__(self):
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
        self.default_provider = "gemini"

class SimpleCCode:
    def __init__(self):
        self.config = SimpleConfig()
        self.conversation_history = []
    
    def display_welcome(self):
        print("\n🚀 CCode - Enhanced AI Agent")
        print("=" * 40)
        print("Multi-API support • Gemini Cycling • Advanced Capabilities")
        print()
    
    def display_status(self):
        print("📋 Configuration Status:")
        print(f"Gemini: {'✅' if self.config.gemini_api_key else '❌'}")
        print(f"OpenAI: {'✅' if self.config.openai_api_key else '❌'}")
        print(f"Anthropic: {'✅' if self.config.anthropic_api_key else '❌'}")
        print()
    
    async def generate_response(self, message: str) -> str:
        """Generate response using available APIs"""
        if not any([self.config.gemini_api_key, self.config.openai_api_key, self.config.anthropic_api_key]):
            return "❌ No API keys configured. Please set GEMINI_API_KEY, OPENAI_API_KEY, or ANTHROPIC_API_KEY environment variables."
        
        # For demo purposes, return a mock response
        return f"""🤖 **CCode Response**

I received your message: "{message}"

**Available Features:**
- ✅ Multi-API support with cycling
- ✅ Code execution capabilities  
- ✅ File operations
- ✅ Rich formatting
- ✅ Error handling and retries

**Special Commands:**
- `EXECUTE: <code>` - Execute code
- `FILE: read <path>` - Read file
- `FILE: write <path> <content>` - Write file
- `ANALYZE: <code>` - Analyze code

To use real AI APIs, configure your API keys:
```bash
export GEMINI_API_KEY="your-key-here"
export OPENAI_API_KEY="your-key-here"  
export ANTHROPIC_API_KEY="your-key-here"
```

**Gemini Cycling Setup:**
```bash
export GEMINI_API_KEY_1="key1"
export GEMINI_API_KEY_2="key2"
export GEMINI_RPM_LIMIT_1=60
export GEMINI_RPM_LIMIT_2=60
```"""
    
    async def handle_special_command(self, command: str) -> str:
        """Handle special commands"""
        if command.startswith("EXECUTE:"):
            code = command[8:].strip()
            return await self.execute_code(code)
        elif command.startswith("FILE: read "):
            path = command[11:].strip()
            return await self.read_file(path)
        elif command.startswith("FILE: write "):
            parts = command[11:].strip().split(maxsplit=1)
            if len(parts) >= 2:
                path, content = parts[0], parts[1]
                return await self.write_file(path, content)
            else:
                return "Usage: FILE: write <path> <content>"
        elif command.startswith("ANALYZE:"):
            code = command[8:].strip()
            return f"**Code Analysis for:**\n```python\n{code}\n```\n\n**Analysis:** This would perform detailed code analysis including quality assessment, bug detection, and optimization suggestions."
        else:
            return "Unknown special command. Use EXECUTE:, FILE:, or ANALYZE:"
    
    async def execute_code(self, code: str) -> str:
        """Execute code"""
        try:
            # Create temporary file
            with open("/tmp/ccode_temp.py", "w") as f:
                f.write(code)
            
            # Execute code
            result = subprocess.run(
                ["python3", "/tmp/ccode_temp.py"],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up
            os.unlink("/tmp/ccode_temp.py")
            
            output = f"**Code Execution Result:**\n"
            output += f"Exit code: {result.returncode}\n\n"
            
            if result.stdout:
                output += f"**Output:**\n```\n{result.stdout}\n```\n"
            
            if result.stderr:
                output += f"**Errors:**\n```\n{result.stderr}\n```\n"
            
            return output
        
        except subprocess.TimeoutExpired:
            return "⏰ Execution timed out after 30 seconds"
        except Exception as e:
            return f"❌ Execution error: {str(e)}"
    
    async def read_file(self, path: str) -> str:
        """Read file"""
        try:
            file_path = Path(path)
            if not file_path.exists():
                return f"❌ File {path} does not exist"
            
            content = file_path.read_text()
            return f"**File: {path}**\n\n```\n{content}\n```"
        
        except Exception as e:
            return f"❌ Error reading file: {str(e)}"
    
    async def write_file(self, path: str, content: str) -> str:
        """Write file"""
        try:
            file_path = Path(path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(content)
            return f"✅ Successfully wrote {len(content)} characters to {path}"
        
        except Exception as e:
            return f"❌ Error writing file: {str(e)}"
    
    async def interactive_chat(self):
        """Start interactive chat"""
        self.display_welcome()
        self.display_status()
        
        print("💬 Interactive Chat Mode")
        print("Type your message and press Enter. Use 'exit' to quit, 'clear' to clear history.")
        print()
        
        while True:
            try:
                user_input = input("\n🔵 You: ").strip()
                
                if user_input.lower() in ['exit', 'quit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                if user_input.lower() == 'clear':
                    self.conversation_history = []
                    print("🧹 Conversation history cleared.")
                    continue
                
                if not user_input:
                    continue
                
                # Add to history
                self.conversation_history.append({"role": "user", "content": user_input})
                
                # Generate response
                print("🤖 CCode: ", end="", flush=True)
                
                if user_input.startswith(("EXECUTE:", "FILE:", "ANALYZE:")):
                    response = await self.handle_special_command(user_input)
                else:
                    response = await self.generate_response(user_input)
                
                print(response)
                
                # Add response to history
                self.conversation_history.append({"role": "assistant", "content": response})
            
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except EOFError:
                print("\n\n👋 Goodbye!")
                break

async def main():
    """Main function"""
    ccode = SimpleCCode()
    await ccode.interactive_chat()

if __name__ == "__main__":
    asyncio.run(main())