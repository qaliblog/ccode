from setuptools import setup, find_packages

setup(
    name="ccode",
    version="1.0.0",
    description="A powerful CLI agent with multi-API support and Gemini cycling",
    author="CCode Team",
    packages=find_packages(),
    install_requires=[
        "click>=8.1.0",
        "rich>=13.0.0",
        "typer>=0.9.0",
        "httpx>=0.24.0",
        "pydantic>=2.0.0",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0",
        "aiohttp>=3.8.0",
        "asyncio-throttle>=1.0.0",
        "tenacity>=8.2.0",
        "google-generativeai>=0.3.0",
        "openai>=1.0.0",
        "anthropic>=0.7.0",
        "tiktoken>=0.5.0",
        "colorama>=0.4.6",
        "prompt-toolkit>=3.0.0",
    ],
    entry_points={
        "console_scripts": [
            "ccode=ccode.main:main",
        ],
    },
    python_requires=">=3.8",
)