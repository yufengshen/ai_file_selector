import os
import os
from typing import List, Dict
from litellm import completion
from tenacity import retry, wait_exponential, stop_after_attempt

from .models import SelectionResult, FileSummary
from .config import Config

class LLMFileSelector:
    def __init__(self, model: str = None):
        self.model = "gemini/gemini-2.0-flash"
#        self.api_key = os.getenv("MOONSHOT_API_KEY")
        self.api_key = "AIzaSyA5NlQBj-xmLaGR3lKzrRDmL9dloMR44c0"
        print(self.api_key)
        
        # 设置moonshot的base_url
#        os.environ["OPENAI_API_BASE"] = "https://api.moonshot.cn/v1"
        
        if not self.api_key and ("moonshot" in self.model or "gpt" in self.model):
            print("警告: 未设置 MOONSHOT_API_KEY 环境变量")
    
    @retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(3))
    def _call_llm(self, messages: List[Dict[str, str]]) -> str:
        """调用LLM API，带重试机制"""
        # 为moonshot设置环境变量
 #       os.environ["MOONSHOT_API_BASE"] = "https://api.moonshot.ai/v1"
#        os.environ["MOONSHOT_API_KEY"] = self.api_key
        
        response = completion(
            model="gemini/gemini-2.0-flash",
            messages=messages,
            temperature=0.1,
            max_tokens=800
        )
        print(response)
        return response.choices[0].message.content
    
    def select_files(self, files: List[FileSummary], query: str) -> SelectionResult:
        """基于用户查询选择最相关的文件"""
        if not files:
            return SelectionResult(
                selected_files=[],
                reasoning="没有找到任何文件",
                confidence=0.0
            )
        
        # 构建prompt
        prompt = self._build_prompt(files, query)
        
        try:
            messages = [{"role": "user", "content": prompt}]
            response_text = self._call_llm(messages)
            
            return self._parse_response(response_text)
            
        except Exception as e:
            print(f"LLM调用失败: {e}")
            return SelectionResult(
                selected_files=[],
                reasoning=f"处理查询时出错: {e}",
                confidence=0.0
            )
    
    def _build_prompt(self, files: List[FileSummary], query: str) -> str:
        """构建发送到LLM的prompt"""
        
        # 构建文件列表
        files_text = []
        for i, file in enumerate(files, 1):
            files_text.append(f"文件{i}: {file.path}")
            files_text.append(f"时间: {file.time_range or '未知'}")
            files_text.append(f"摘要: {file.summary}")
            files_text.append(f"关键词: {', '.join(file.keywords)}")
            files_text.append(f"文件大小: {file.file_size} bytes")
            files_text.append("")
        
        files_list = "\n".join(files_text)
        
        prompt = f"""你是一个智能文件选择助手。请根据用户的查询意图，从以下文件中选择最相关的文件。

当前共有 {len(files)} 个文件：

{files_list}

用户查询: {query}

请分析用户的意图，选择1-5个最相关的文件，并详细解释为什么选择这些文件。

输出要求：
1. 选择的文件：列出文件完整路径
2. 选择理由：详细解释每个文件与查询意图的相关性
3. 回答使用中文

请严格按照以下格式输出：

选择的文件:
- 文件1路径
- 文件2路径（如需要）

选择理由:
[详细解释为什么选择这些文件，每个文件的相关性]
"""

        return prompt
    
    def _parse_response(self, response_text: str) -> SelectionResult:
        """解析LLM的响应"""
        selected_files = []
        reasoning = ""
        
        # 解析选择的文件
        lines = response_text.strip().split('\n')
        in_files_section = False
        in_reasoning_section = False
        
        for line in lines:
            line = line.strip()
            
            if "选择的文件:" in line.lower():
                in_files_section = True
                in_reasoning_section = False
                continue
            elif "选择理由:" in line.lower():
                in_reasoning_section = True
                in_files_section = False
                continue
            
            if in_files_section and line.startswith('-') and line.strip('- '):
                file_path = line.strip('- ').strip()
                if file_path:
                    selected_files.append(file_path)
            elif in_reasoning_section:
                reasoning += line + "\n"
        
        # 如果没有解析成功，尝试备用解析
        if not selected_files or not reasoning:
            selected_files, reasoning = self._fallback_parse(response_text)
        
        return SelectionResult(
            selected_files=selected_files,
            reasoning=reasoning.strip(),
            confidence=0.8  # 简化版，实际可以基于模型置信度
        )
    
    def _fallback_parse(self, response_text: str) -> tuple[List[str], str]:
        """备用解析逻辑"""
        import re
        
        # 提取文件路径（匹配绝对路径或相对路径）
        path_pattern = r'(?:\./)?[\w\-./]+\.(?:md|txt|py|js|ts|docx|pdf)'
        files = re.findall(path_pattern, response_text)
        
        # 如果没有找到文件，返回整个响应作为理由
        if not files:
            return [], response_text
        
        # 去重并清理
        unique_files = list(set(files))
        
        return unique_files, response_text
    
    def test_connection(self) -> bool:
        """测试LLM连接"""
        try:
            # 为moonshot设置环境变量
            if "moonshot" in self.model:
                os.environ["OPENAI_API_BASE"] = "https://api.moonshot.cn/v1"
                os.environ["OPENAI_API_KEY"] = self.api_key
            
            messages = [{"role": "user", "content": "你好"}]
            response = completion(
                model=self.model,
                messages=messages,
                max_tokens=10
            )
            return bool(response.choices)
        except Exception as e:
            print(f"连接测试失败: {e}")
            return False
