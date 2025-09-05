#!/usr/bin/env python3
"""
CCode Demo Script
Demonstrates the capabilities of CCode
"""

import asyncio
import os
from ccode.config import ConfigManager
from ccode.api_manager import APIManager
from ccode.agent import CCodeAgent

async def demo():
    """Run CCode demo"""
    print("🚀 CCode Demo - Enhanced AI Agent")
    print("=" * 50)
    
    # Initialize components
    config_manager = ConfigManager()
    config = config_manager.get_config()
    api_manager = APIManager(config)
    agent = CCodeAgent(api_manager, config)
    
    print("\n📋 Configuration Status:")
    print(f"Default Provider: {config.default_provider}")
    print(f"Gemini APIs: {len(config.gemini.apis)}")
    print(f"OpenAI: {'✅' if config.openai else '❌'}")
    print(f"Anthropic: {'✅' if config.anthropic else '❌'}")
    
    # Demo messages
    demo_messages = [
        {
            "role": "user",
            "content": "Hello! Can you help me write a Python function to calculate fibonacci numbers?"
        }
    ]
    
    print("\n🤖 Demo Conversation:")
    print("User: Hello! Can you help me write a Python function to calculate fibonacci numbers?")
    
    try:
        # Generate response
        response = await agent.generate_response(demo_messages)
        print(f"Assistant: {response[:200]}...")
        
        # Demo code execution
        print("\n💻 Code Execution Demo:")
        code = """
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Test the function
for i in range(10):
    print(f"fibonacci({i}) = {fibonacci(i)}")
"""
        
        print("Executing code...")
        exec_result = await agent._execute_code(code)
        print(f"Result: {exec_result}")
        
    except Exception as e:
        print(f"Demo error: {e}")
        print("Note: This demo requires API keys to be configured.")
    
    print("\n✨ Demo completed!")
    print("To use CCode:")
    print("1. Set up API keys: ccode setup")
    print("2. Start interactive chat: ccode chat")

if __name__ == "__main__":
    asyncio.run(demo())