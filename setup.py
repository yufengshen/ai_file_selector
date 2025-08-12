from setuptools import setup, find_packages

setup(
    name="ai-file-selector",
    version="0.1.0",
    description="AI-powered intelligent file selection based on natural language queries",
    author="AI",
    packages=find_packages(),
    install_requires=[
        "litellm>=1.0.0",
        "openai>=1.0.0",
        "typer>=0.9.0",
        "pydantic>=2.0.0",
        "python-dateutil>=2.8.0",
        "watchdog>=3.0.0",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "ai-selector=ai_selector.cli:app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)