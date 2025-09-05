#!/usr/bin/env python3
"""
Test script to verify CCode installation
"""

import sys
import importlib

def test_imports():
    """Test if all required modules can be imported"""
    required_modules = [
        'typer',
        'rich',
        'httpx',
        'pydantic',
        'google.generativeai',
        'openai',
        'anthropic',
        'tenacity',
        'aiofiles',
        'yaml'
    ]
    
    print("🧪 Testing CCode Installation")
    print("=" * 40)
    
    failed_imports = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    print("\n📦 Testing CCode modules")
    print("-" * 30)
    
    ccode_modules = [
        'ccode',
        'ccode.config',
        'ccode.api_manager',
        'ccode.agent',
        'ccode.cli',
        'ccode.main'
    ]
    
    for module in ccode_modules:
        try:
            importlib.import_module(module)
            print(f"✅ {module}")
        except ImportError as e:
            print(f"❌ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\n❌ Installation incomplete. Failed imports: {failed_imports}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n🎉 All tests passed! CCode is ready to use.")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)