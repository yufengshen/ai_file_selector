# AI文件选择器 🤖

一个基于自然语言查询的智能文件选择工具，能够根据你的意图从大量文件中选择最相关的文件。

## 功能特性

- 📁 **智能文件扫描**：支持增量更新，只处理变更的文件
- 🧠 **自然语言理解**：用日常语言描述需求，AI自动理解并选择文件
- 🔍 **多格式支持**：支持 md, txt, docx, pdf, py, js, ts 等格式
- ⚡ **高效增量**：只处理新增或变更的文件，避免重复工作
- 💾 **本地存储**：所有摘要存储在本地JSON文件，保护隐私
- 🔧 **灵活配置**：支持多种LLM模型和提供商

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 设置环境变量

```bash
# 如果使用OpenAI
export OPENAI_API_KEY="your-api-key-here"

# 如果使用本地模型（可选）
export LITELLM_MODEL="ollama/llama3"
```

### 3. 基本使用

#### 扫描目录
```bash
# 扫描当前目录
python main.py scan

# 扫描指定目录
python main.py scan /path/to/your/documents

# 强制全量重新扫描
python main.py scan --full
```

#### 智能查询
```bash
# 查询工作相关的文件
python main.py query "帮我看下这周的工作进展"

# 查询会议纪要
python main.py query "找出上周的项目会议记录"

# 查询特定主题
python main.py query "关于产品发布的相关文档"
```

#### 其他命令
```bash
# 查看状态
python main.py status

# 测试LLM连接
python main.py test

# 清理不存在的文件记录
python main.py cleanup

# 查看配置
python main.py config
```

## 使用示例

### 场景1：工作周报
```bash
# 1. 扫描工作目录
python main.py scan ~/Documents/work

# 2. 查询本周vs上周的进展
python main.py query "对比本周和上周的工作进展"
```

### 场景2：会议纪要
```bash
# 1. 扫描会议记录目录
python main.py scan ~/Documents/meetings

# 2. 查询特定会议
python main.py query "找出产品评审会议的纪要"
```

## 配置说明

### 存储位置
- 默认存储：`~/.ai_selector/file_summaries.json`
- 支持格式：`.md`, `.txt`, `.docx`, `.pdf`, `.py`, `.js`, `.ts`

### 环境变量
- `OPENAI_API_KEY`: OpenAI API密钥
- `LITELLM_MODEL`: 模型选择，如 `gpt-4o-mini`, `claude-3-haiku`, `ollama/llama3`

## 高级用法

### 使用本地模型
```bash
# 安装ollama
pip install ollama

# 运行本地模型
export LITELLM_MODEL="ollama/llama3"
python main.py query "帮我分析代码文件"
```

### 批量处理
```bash
# 批量扫描多个目录
for dir in projects/*/; do
    python main.py scan "$dir"
done

# 批量查询
python main.py query "找出所有技术文档"
```

## 故障排除

### 常见问题

1. **API连接失败**
   ```bash
   python main.py test
   ```

2. **文件扫描失败**
   ```bash
   # 检查文件权限
   ls -la /path/to/directory
   
   # 清理并重新扫描
   python main.py cleanup
   python main.py scan --full
   ```

3. **结果不准确**
   - 确保文件内容足够描述性
   - 尝试更具体的查询
   - 检查文件是否已正确扫描

### 依赖问题

部分文件格式需要额外依赖：
```bash
# PDF支持
pip install PyPDF2

# Word文档支持
pip install python-docx
```

## 项目结构

```
ai-selector/
├── ai_selector/
│   ├── __init__.py
│   ├── cli.py          # 命令行接口
│   ├── config.py       # 配置管理
│   ├── models.py       # 数据模型
│   ├── preprocessor.py # 文件预处理
│   ├── scanner.py      # 目录扫描器
│   ├── storage.py      # JSON存储管理
│   └── llm_selector.py # LLM选择引擎
├── main.py            # 主入口
├── requirements.txt   # 依赖列表
└── setup.py          # 安装配置
```

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License