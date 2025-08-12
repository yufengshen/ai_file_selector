from pathlib import Path
from typing import Dict, Set, List
import time

from .preprocessor import FilePreprocessor
from .storage import JsonStorage
from .models import FileSummary

class IncrementalScanner:
    def __init__(self, scan_dir: Path = None):
        self.scan_dir = scan_dir or Path.cwd()
        self.preprocessor = FilePreprocessor()
        self.storage = JsonStorage()
    
    def scan_directory(self, force_full: bool = False) -> Dict[str, int]:
        """扫描目录并更新存储
        
        Args:
            force_full: 是否强制全量扫描
            
        Returns:
            扫描统计信息
        """
        print(f"开始扫描目录: {self.scan_dir}")
        
        # 获取当前目录下的所有文件
        all_files = self.preprocessor.scan_directory(self.scan_dir)
        
        # 构建当前文件状态
        current_files = {}
        for file_path in all_files:
            try:
                file_hash = self.preprocessor.calculate_hash(file_path)
                if file_hash:  # 确保哈希计算成功
                    current_files[str(file_path)] = file_hash
            except Exception as e:
                print(f"跳过文件 {file_path}: {e}")
        
        if force_full:
            # 全量扫描：重新处理所有文件
            return self._full_scan(current_files)
        else:
            # 增量扫描：只处理变更的文件
            return self._incremental_scan(current_files)
    
    def _incremental_scan(self, current_files: Dict[str, str]) -> Dict[str, int]:
        """增量扫描"""
        start_time = time.time()
        
        # 获取需要处理的文件
        files_to_update = self.storage.get_files_to_update(current_files)
        files_to_remove = self.storage.get_files_to_remove(set(current_files.keys()))
        
        print(f"发现 {len(files_to_update)} 个新/变更文件")
        print(f"发现 {len(files_to_remove)} 个删除文件")
        
        # 处理新增和变更的文件
        processed_count = 0
        for file_path in files_to_update:
            try:
                file_path_obj = Path(file_path)
                if not file_path_obj.exists():
                    continue
                    
                file_summary = self.preprocessor.process_file(file_path_obj)
                if file_summary:
                    self.storage.add_or_update_file(file_summary)
                    processed_count += 1
                    print(f"已处理: {file_path}")
            except Exception as e:
                print(f"处理文件失败 {file_path}: {e}")
        
        # 处理删除的文件
        removed_count = 0
        for file_path in files_to_remove:
            if self.storage.remove_file(file_path):
                removed_count += 1
                print(f"已删除: {file_path}")
        
        elapsed_time = time.time() - start_time
        
        return {
            "processed_files": processed_count,
            "removed_files": removed_count,
            "total_files": len(current_files),
            "elapsed_time": round(elapsed_time, 2)
        }
    
    def _full_scan(self, current_files: Dict[str, str]) -> Dict[str, int]:
        """全量扫描"""
        start_time = time.time()
        
        print("执行全量扫描...")
        
        # 清空现有存储
        self.storage.data.files.clear()
        
        processed_count = 0
        for file_path, file_hash in current_files.items():
            try:
                file_path_obj = Path(file_path)
                file_summary = self.preprocessor.process_file(file_path_obj)
                if file_summary:
                    self.storage.add_or_update_file(file_summary)
                    processed_count += 1
                    print(f"已处理: {file_path}")
            except Exception as e:
                print(f"处理文件失败 {file_path}: {e}")
        
        elapsed_time = time.time() - start_time
        
        return {
            "processed_files": processed_count,
            "removed_files": 0,
            "total_files": len(current_files),
            "elapsed_time": round(elapsed_time, 2)
        }
    
    def cleanup_storage(self) -> int:
        """清理存储中不存在的文件"""
        return self.storage.cleanup_storage()
    
    def get_storage_stats(self) -> Dict[str, int]:
        """获取存储统计信息"""
        return self.storage.get_storage_stats()
    
    def get_all_files(self) -> List[FileSummary]:
        """获取所有文件摘要"""
        return list(self.storage.get_all_files().values())