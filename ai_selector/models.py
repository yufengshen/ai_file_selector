from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

class FileSummary(BaseModel):
    path: str
    hash: str
    mtime: float
    summary: str
    keywords: List[str] = Field(default_factory=list)
    time_range: Optional[str] = None
    file_size: int = 0
    last_modified: datetime = Field(default_factory=datetime.now)

class StorageData(BaseModel):
    files: Dict[str, FileSummary] = Field(default_factory=dict)
    last_scan: datetime = Field(default_factory=datetime.now)
    total_files: int = 0

class SelectionResult(BaseModel):
    selected_files: List[str]
    reasoning: str
    confidence: float = 0.0