"""
Enhanced CCode Agent with advanced capabilities
"""

import asyncio
import json
import re
import subprocess
import tempfile
from typing import List, Dict, Any, Optional, AsyncGenerator
from pathlib import Path
import aiofiles

from .api_manager import APIManager, APIError
from .config import Config

class CCodeAgent:
    """Enhanced AI agent with advanced capabilities"""
    
    def __init__(self, api_manager: APIManager, config: Config):
        self.api_manager = api_manager
        self.config = config
        self.system_prompt = self._build_system_prompt()
        self.conversation_context = []
    
    def _build_system_prompt(self) -> str:
        """Build the system prompt for the agent"""
        return """You are CCode, an advanced AI coding assistant with enhanced capabilities. You are designed to be more powerful than standard AI assistants and can:

1. **Code Analysis & Generation**: Write, analyze, debug, and optimize code in any programming language
2. **File Operations**: Read, write, and manipulate files and directories
3. **System Integration**: Execute system commands and interact with the environment
4. **Multi-API Support**: You have access to multiple AI providers with automatic failover
5. **Advanced Reasoning**: Complex problem-solving and multi-step analysis
6. **Real-time Processing**: Stream responses and handle long-running tasks

**Capabilities:**
- Execute code in multiple languages (Python, JavaScript, Bash, etc.)
- Analyze and modify file systems
- Perform web searches and API calls
- Handle complex debugging scenarios
- Provide detailed explanations with examples
- Generate comprehensive documentation

**Response Format:**
- Use clear, structured responses
- Include code examples with syntax highlighting
- Provide step-by-step explanations for complex tasks
- Always consider security and best practices
- Be thorough but concise

**Special Commands:**
- Use `EXECUTE:` prefix for code execution
- Use `FILE:` prefix for file operations
- Use `SEARCH:` prefix for web searches
- Use `ANALYZE:` prefix for code analysis

You are helpful, accurate, and always strive to provide the best possible solution."""
    
    async def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        stream: bool = False,
        **kwargs
    ) -> str:
        """Generate response with enhanced capabilities"""
        # Add system prompt if not present
        if not messages or messages[0]["role"] != "system":
            messages = [{"role": "system", "content": self.system_prompt}] + messages
        
        # Process special commands
        user_message = messages[-1]["content"] if messages else ""
        if user_message.startswith(("EXECUTE:", "FILE:", "SEARCH:", "ANALYZE:")):
            return await self._handle_special_command(user_message, messages, provider, stream, **kwargs)
        
        # Regular response generation
        if stream:
            return await self._stream_response(messages, provider, **kwargs)
        else:
            return await self.api_manager.generate_response(messages, provider, **kwargs)
    
    async def _handle_special_command(
        self, 
        command: str, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        stream: bool = False,
        **kwargs
    ) -> str:
        """Handle special commands"""
        if command.startswith("EXECUTE:"):
            return await self._execute_code(command[8:].strip(), messages, provider, **kwargs)
        elif command.startswith("FILE:"):
            return await self._handle_file_operation(command[5:].strip(), messages, provider, **kwargs)
        elif command.startswith("SEARCH:"):
            return await self._perform_search(command[7:].strip(), messages, provider, **kwargs)
        elif command.startswith("ANALYZE:"):
            return await self._analyze_code(command[8:].strip(), messages, provider, **kwargs)
        else:
            return "Unknown special command. Use EXECUTE:, FILE:, SEARCH:, or ANALYZE:"
    
    async def _execute_code(
        self, 
        code: str, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> str:
        """Execute code and return results"""
        try:
            # Detect language
            language = self._detect_language(code)
            
            if language == "python":
                return await self._execute_python(code)
            elif language == "bash" or language == "shell":
                return await self._execute_bash(code)
            elif language == "javascript":
                return await self._execute_javascript(code)
            else:
                return f"Language {language} not supported for execution"
        
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    def _detect_language(self, code: str) -> str:
        """Detect programming language from code"""
        code_lower = code.lower().strip()
        
        if code_lower.startswith(("python", "#!/usr/bin/env python", "#!/usr/bin/python")):
            return "python"
        elif code_lower.startswith(("bash", "#!/bin/bash", "#!/usr/bin/env bash")):
            return "bash"
        elif code_lower.startswith(("node", "#!/usr/bin/env node", "javascript")):
            return "javascript"
        elif "import " in code and ("def " in code or "class " in code):
            return "python"
        elif "#!/" in code:
            return "bash"
        else:
            return "python"  # Default to Python
    
    async def _execute_python(self, code: str) -> str:
        """Execute Python code"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute code
            result = subprocess.run(
                ['python', temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up
            Path(temp_file).unlink()
            
            output = f"Exit code: {result.returncode}\n"
            if result.stdout:
                output += f"Output:\n{result.stdout}\n"
            if result.stderr:
                output += f"Errors:\n{result.stderr}\n"
            
            return output
        
        except subprocess.TimeoutExpired:
            return "Execution timed out after 30 seconds"
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    async def _execute_bash(self, code: str) -> str:
        """Execute Bash code"""
        try:
            result = subprocess.run(
                ['bash', '-c', code],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = f"Exit code: {result.returncode}\n"
            if result.stdout:
                output += f"Output:\n{result.stdout}\n"
            if result.stderr:
                output += f"Errors:\n{result.stderr}\n"
            
            return output
        
        except subprocess.TimeoutExpired:
            return "Execution timed out after 30 seconds"
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    async def _execute_javascript(self, code: str) -> str:
        """Execute JavaScript code"""
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute code
            result = subprocess.run(
                ['node', temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up
            Path(temp_file).unlink()
            
            output = f"Exit code: {result.returncode}\n"
            if result.stdout:
                output += f"Output:\n{result.stdout}\n"
            if result.stderr:
                output += f"Errors:\n{result.stderr}\n"
            
            return output
        
        except subprocess.TimeoutExpired:
            return "Execution timed out after 30 seconds"
        except Exception as e:
            return f"Execution error: {str(e)}"
    
    async def _handle_file_operation(
        self, 
        operation: str, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> str:
        """Handle file operations"""
        try:
            parts = operation.split(maxsplit=2)
            if len(parts) < 2:
                return "Usage: FILE: <operation> <path> [content]"
            
            cmd = parts[0].lower()
            path = parts[1]
            
            if cmd == "read":
                return await self._read_file(path)
            elif cmd == "write":
                content = parts[2] if len(parts) > 2 else ""
                return await self._write_file(path, content)
            elif cmd == "list":
                return await self._list_directory(path)
            elif cmd == "delete":
                return await self._delete_file(path)
            else:
                return f"Unknown file operation: {cmd}"
        
        except Exception as e:
            return f"File operation error: {str(e)}"
    
    async def _read_file(self, path: str) -> str:
        """Read file contents"""
        try:
            file_path = Path(path)
            if not file_path.exists():
                return f"File {path} does not exist"
            
            async with aiofiles.open(file_path, 'r') as f:
                content = await f.read()
            
            return f"File: {path}\n\n{content}"
        
        except Exception as e:
            return f"Error reading file: {str(e)}"
    
    async def _write_file(self, path: str, content: str) -> str:
        """Write content to file"""
        try:
            file_path = Path(path)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            async with aiofiles.open(file_path, 'w') as f:
                await f.write(content)
            
            return f"Successfully wrote {len(content)} characters to {path}"
        
        except Exception as e:
            return f"Error writing file: {str(e)}"
    
    async def _list_directory(self, path: str) -> str:
        """List directory contents"""
        try:
            dir_path = Path(path)
            if not dir_path.exists():
                return f"Directory {path} does not exist"
            
            if not dir_path.is_dir():
                return f"{path} is not a directory"
            
            items = []
            for item in dir_path.iterdir():
                if item.is_dir():
                    items.append(f"📁 {item.name}/")
                else:
                    size = item.stat().st_size
                    items.append(f"📄 {item.name} ({size} bytes)")
            
            return f"Directory: {path}\n\n" + "\n".join(sorted(items))
        
        except Exception as e:
            return f"Error listing directory: {str(e)}"
    
    async def _delete_file(self, path: str) -> str:
        """Delete file or directory"""
        try:
            file_path = Path(path)
            if not file_path.exists():
                return f"File {path} does not exist"
            
            if file_path.is_dir():
                import shutil
                shutil.rmtree(file_path)
                return f"Successfully deleted directory {path}"
            else:
                file_path.unlink()
                return f"Successfully deleted file {path}"
        
        except Exception as e:
            return f"Error deleting {path}: {str(e)}"
    
    async def _perform_search(
        self, 
        query: str, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> str:
        """Perform web search (placeholder implementation)"""
        # This would integrate with a search API like Google Search API
        # For now, return a placeholder response
        return f"Search functionality would search for: {query}\n\nNote: Web search integration requires additional API setup."
    
    async def _analyze_code(
        self, 
        code: str, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> str:
        """Analyze code and provide insights"""
        analysis_prompt = f"""Analyze the following code and provide detailed insights:

```python
{code}
```

Please provide:
1. Code quality assessment
2. Potential bugs or issues
3. Performance optimizations
4. Security considerations
5. Best practices recommendations
6. Alternative implementations if applicable

Be thorough and specific in your analysis."""
        
        analysis_messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": analysis_prompt}
        ]
        
        return await self.api_manager.generate_response(analysis_messages, provider, **kwargs)
    
    async def _stream_response(
        self, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response from API"""
        async for chunk in self.api_manager.stream_response(messages, provider, **kwargs):
            yield chunk
    
    def add_context(self, context: str):
        """Add context to the conversation"""
        self.conversation_context.append(context)
    
    def clear_context(self):
        """Clear conversation context"""
        self.conversation_context = []
    
    def get_context(self) -> List[str]:
        """Get current conversation context"""
        return self.conversation_context.copy()