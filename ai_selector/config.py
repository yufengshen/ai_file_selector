from pathlib import Path
from typing import List
import os

class Config:
    # 存储文件路径
    STORAGE_FILE = Path.home() / ".ai_selector" / "file_summaries.json"
    
    # 默认扫描的目录
    DEFAULT_SCAN_DIR = Path.cwd()
    
    # 支持的文件扩展名
    SUPPORTED_EXTENSIONS = {'.md', '.txt', '.docx', '.pdf', '.py', '.js', '.ts'}
    
    # LLM配置
    DEFAULT_MODEL = "gemini-2.0-flash-exp"
    
    # 预处理配置
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    SUMMARY_MAX_TOKENS = 2000
    
    @classmethod
    def ensure_storage_dir(cls):
        cls.STORAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        return cls.STORAGE_FILE
