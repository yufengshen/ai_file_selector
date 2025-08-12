import json
from pathlib import Path
from typing import Dict, List, Optional, Set
from datetime import datetime

from .models import StorageData, FileSummary
from .config import Config

class JsonStorage:
    def __init__(self, storage_path: Optional[Path] = None):
        self.storage_path = storage_path or Config.ensure_storage_dir()
        self.data = self._load_storage()
    
    def _load_storage(self) -> StorageData:
        """加载存储数据"""
        if not self.storage_path.exists():
            return StorageData()
        
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return StorageData(**data)
        except Exception as e:
            print(f"Error loading storage: {e}")
            return StorageData()
    
    def _save_storage(self) -> None:
        """保存存储数据"""
        try:
            # 确保目录存在
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 更新元数据
            self.data.last_scan = datetime.now()
            self.data.total_files = len(self.data.files)
            
            # 保存到文件
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump(self.data.dict(), f, indent=2, ensure_ascii=False, default=str)
        except Exception as e:
            print(f"Error saving storage: {e}")
    
    def get_all_files(self) -> Dict[str, FileSummary]:
        """获取所有文件摘要"""
        return self.data.files.copy()
    
    def get_file_by_path(self, path: str) -> Optional[FileSummary]:
        """根据路径获取文件摘要"""
        return self.data.files.get(path)
    
    def add_or_update_file(self, file_summary: FileSummary) -> None:
        """添加或更新文件摘要"""
        self.data.files[file_summary.path] = file_summary
        self._save_storage()
    
    def remove_file(self, file_path: str) -> bool:
        """删除文件摘要"""
        if file_path in self.data.files:
            del self.data.files[file_path]
            self._save_storage()
            return True
        return False
    
    def get_stored_file_paths(self) -> Set[str]:
        """获取已存储的文件路径集合"""
        return set(self.data.files.keys())
    
    def get_files_to_update(self, current_files: Dict[str, str]) -> Set[str]:
        """获取需要更新的文件
        
        Args:
            current_files: 当前文件路径到哈希的映射
            
        Returns:
            需要更新的文件路径集合
        """
        to_update = set()
        
        for file_path, current_hash in current_files.items():
            stored_file = self.data.files.get(file_path)
            if not stored_file or stored_file.hash != current_hash:
                to_update.add(file_path)
        
        return to_update
    
    def get_files_to_remove(self, current_file_paths: Set[str]) -> Set[str]:
        """获取需要删除的文件路径"""
        stored_paths = set(self.data.files.keys())
        return stored_paths - current_file_paths
    
    def is_file_changed(self, file_path: str, current_hash: str) -> bool:
        """检查文件是否已变更"""
        stored_file = self.data.files.get(file_path)
        return not stored_file or stored_file.hash != current_hash
    
    def cleanup_storage(self) -> int:
        """清理不存在的文件记录"""
        removed_count = 0
        stored_paths = list(self.data.files.keys())
        
        for path in stored_paths:
            if not Path(path).exists():
                del self.data.files[path]
                removed_count += 1
        
        if removed_count > 0:
            self._save_storage()
        
        return removed_count
    
    def get_storage_stats(self) -> Dict[str, int]:
        """获取存储统计信息"""
        return {
            "total_files": len(self.data.files),
            "last_scan": self.data.last_scan.isoformat(),
            "storage_size_mb": self.storage_path.stat().st_size / (1024 * 1024) if self.storage_path.exists() else 0
        }