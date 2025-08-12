#!/usr/bin/env python3
"""
AI文件选择器 - 智能文件选择工具

使用方法:
    python main.py scan                    # 扫描当前目录
    python main.py scan /path/to/dir       # 扫描指定目录
    python main.py query "帮我看下这周的工作"  # 查询文件
    python main.py status                  # 查看状态
    python main.py test                    # 测试LLM连接
"""

import sys
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from ai_selector.cli import app

if __name__ == "__main__":
    app()