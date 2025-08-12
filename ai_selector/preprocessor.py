import hashlib
import os
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import re

try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import PyPDF2
    HAS_PDF2 = True
except ImportError:
    HAS_PDF2 = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

from .models import FileSummary
from .config import Config

class FilePreprocessor:
    def __init__(self):
        self.supported_extensions = Config.SUPPORTED_EXTENSIONS
    
    def scan_directory(self, directory: Path) -> List[Path]:
        """扫描目录获取所有支持的文件"""
        files = []
        for ext in self.supported_extensions:
            files.extend(directory.rglob(f"*{ext}"))
        return [f for f in files if f.is_file() and f.stat().st_size <= Config.MAX_FILE_SIZE]
    
    def calculate_hash(self, file_path: Path) -> str:
        """计算文件哈希值"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
        except Exception:
            return ""
        return hash_md5.hexdigest()
    
    def extract_text(self, file_path: Path) -> str:
        """提取文件文本内容"""
        try:
            if file_path.suffix.lower() == '.pdf':
                return self._extract_pdf(file_path)
            elif file_path.suffix.lower() == '.docx' and HAS_DOCX:
                return self._extract_docx(file_path)
            else:
                return self._extract_text(file_path)
        except Exception as e:
            print(f"Error extracting text from {file_path}: {e}")
            return ""
    
    def _extract_text(self, file_path: Path) -> str:
        """提取纯文本文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            with open(file_path, 'r', encoding='gbk', errors='ignore') as f:
                return f.read()
    
    def _extract_pdf(self, file_path: Path) -> str:
        """提取PDF文本，支持中文"""
        text = ""
        
        # 方法1: 使用pdfplumber（更好支持中文）
        if HAS_PDFPLUMBER:
            try:
                text = self._extract_pdf_with_pdfplumber(file_path)
                if text.strip():  # 如果成功提取到文本
                    print(f"✅ PDF {file_path.name} 使用pdfplumber提取成功")
                    return text
            except Exception as e:
                print(f"pdfplumber提取失败: {e}")
        
        # 方法2: 使用PyPDF2作为回退
        if HAS_PDF2:
            try:
                text = self._extract_pdf_with_pypdf2(file_path)
                if text.strip():
                    print(f"✅ PDF {file_path.name} 使用PyPDF2提取成功")
                    return text
            except Exception as e:
                print(f"PyPDF2提取失败: {e}")
        
        # 方法3: 使用pdfminer.six（如果安装的话）
        try:
            import io
            from pdfminer.high_level import extract_text
            text = extract_text(str(file_path))
            if text.strip():
                print(f"✅ PDF {file_path.name} 使用pdfminer提取成功")
                return text
        except ImportError:
            pass  # pdfminer未安装
        except Exception as e:
            print(f"pdfminer提取失败: {e}")
        
        print(f"❌ PDF {file_path.name} 所有提取方法都失败")
        return ""
    
    def _extract_pdf_with_pdfplumber(self, file_path: Path) -> str:
        """使用pdfplumber提取PDF文本"""
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"[第{i+1}页]\n{page_text}\n\n"
        except Exception as e:
            print(f"pdfplumber错误: {e}")
        return text
    
    def _extract_pdf_with_pypdf2(self, file_path: Path) -> str:
        """使用PyPDF2提取PDF文本"""
        text = ""
        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for i, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        # 处理编码问题
                        try:
                            # 尝试不同的编码方式
                            text += f"[第{i+1}页]\n{page_text}\n\n"
                        except UnicodeDecodeError:
                            # 尝试utf-8编码
                            text += f"[第{i+1}页]\n{page_text.encode('utf-8').decode('utf-8', 'ignore')}\n\n"
        except Exception as e:
            print(f"PyPDF2错误: {e}")
        return text
    
    def _extract_docx(self, file_path: Path) -> str:
        """提取Word文档文本"""
        try:
            doc = Document(file_path)
            return "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            print(f"Error reading DOCX {file_path}: {e}")
            return ""
    
    def extract_time_range(self, content: str, file_path: Path) -> Optional[str]:
        """从文件名和内容提取时间范围"""
        # 从文件名提取日期
        filename = file_path.name.lower()
        
        # 常见日期格式
        date_patterns = [
            r'(\d{4}-\d{1,2}-\d{1,2})',  # 2024-08-01
            r'(\d{1,2}/\d{1,2}/\d{4})',  # 08/01/2024
            r'(\d{1,2}-\d{1,2}-\d{4})',  # 08-01-2024
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, filename)
            if matches:
                return matches[0]
        
        # 从内容提取时间相关词
        time_words = ['今天', '昨天', '本周', '上周', '本月', '上月']
        for word in time_words:
            if word in content:
                return word
        
        # 使用文件修改时间
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        return mtime.strftime("%Y-%m-%d")
    
    def generate_summary(self, content: str, max_length: int = 2000) -> str:
        """使用Gemini API生成智能摘要"""
        if not content:
            return "空文件"
        
        # 限制内容长度避免API限制
        content_preview = content[:10000]  # 取前10000字符
        
        prompt = f"""请为以下文件内容生成一个详细的摘要，约1500-2000字，包含以下信息：

1. **文件主要内容**：用简洁的语言概括文件的核心内容
2. **关键信息提取**：提取重要的数据、结论、决策点
3. **时间相关**：如果有时间信息，请明确指出
4. **涉及主题**：列出文件涉及的主要主题和关键词
5. **重要细节**：包含具体的细节和上下文
6. **文件用途**：说明这份文件的用途和重要性

文件内容：
{content_preview}

请用中文生成详细摘要："""

        try:
            # 使用Gemini生成摘要
            from .gemini_selector import GeminiFileSelector
            temp_selector = GeminiFileSelector()
            
            if temp_selector.api_key:
                # 使用Gemini API生成摘要
                response = temp_selector.model.generate_content(prompt)
                summary = response.text.strip()
                
                # 确保摘要长度
                if len(summary) < 500:
                    # 如果摘要太短，补充内容
                    summary = self._generate_fallback_summary(content, max_length)
            else:
                # 回退到本地摘要
                summary = self._generate_fallback_summary(content, max_length)
                
        except Exception as e:
            print(f"Gemini摘要生成失败: {e}")
            summary = self._generate_fallback_summary(content, max_length)
        
        # 输出到屏幕
        print(f"\n📄 生成摘要 ({len(summary)}字符):")
        print("=" * 50)
        print(summary[:300] + "..." if len(summary) > 300 else summary)
        print("=" * 50)
        
        return summary
    
    def _generate_fallback_summary(self, content: str, max_length: int) -> str:
        """本地回退摘要生成"""
        if not content:
            return "空文件"
        
        # 统计信息
        lines = content.split('\n')
        words = len(content.split())
        chars = len(content)
        
        # 提取关键段落
        key_paragraphs = []
        current_paragraph = ""
        
        for line in lines:
            line = line.strip()
            if line:
                if len(line) > 20:  # 有意义的行
                    key_paragraphs.append(line)
                if len(current_paragraph) < max_length:
                    current_paragraph += " " + line
        
        # 构建摘要
        summary_parts = [
            f"文件长度: {chars}字符, {words}词, {len(lines)}行",
            "主要内容包括："
        ]
        
        # 添加关键段落
        for para in key_paragraphs[:10]:  # 最多取10个关键段落
            if len(' '.join(summary_parts)) < max_length * 0.8:
                summary_parts.append(f"- {para[:200]}..." if len(para) > 200 else f"- {para}")
        
        summary = '\n'.join(summary_parts)
        
        # 确保不超过最大长度
        if len(summary) > max_length:
            summary = summary[:max_length] + "..."
        
        return summary
    
    def extract_keywords(self, content: str) -> List[str]:
        """提取关键词（简化版）"""
        if not content:
            return []
        
        # 简单的关键词提取：取高频词
        words = re.findall(r'\b\w+\b', content.lower())
        # 过滤常见词
        stop_words = {'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'a', 'an', 'is', 'are', 'was', 'were'}
        keywords = [w for w in words if len(w) > 3 and w not in stop_words]
        
        # 返回前10个最常见的词
        from collections import Counter
        return [w for w, _ in Counter(keywords).most_common(10)]
    
    def process_file(self, file_path: Path) -> Optional[FileSummary]:
        """处理单个文件"""
        try:
            content = self.extract_text(file_path)
            if not content:
                return None
            
            # 调试输出：显示提取的纯文本
            print(f"\n🔍 处理文件: {file_path.name}")
            print("=" * 60)
            print("📄 提取的纯文本内容:")
            print("-" * 60)
            
            # 显示前500字符（或全部内容）
            preview = content[:500] + "..." if len(content) > 500 else content
            print(preview)
            print(f"\n📊 文本统计: {len(content)}字符, {len(content.split())}词")
            print("=" * 60)
            
            file_hash = self.calculate_hash(file_path)
            file_stat = file_path.stat()
            
            return FileSummary(
                path=str(file_path),
                hash=file_hash,
                mtime=file_stat.st_mtime,
                summary=self.generate_summary(content),
                keywords=self.extract_keywords(content),
                time_range=self.extract_time_range(content, file_path),
                file_size=file_stat.st_size
            )
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return None