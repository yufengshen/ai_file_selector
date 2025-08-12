import typer
from pathlib import Path
from typing import Optional
import os

from .scanner import IncrementalScanner
from .gemini_selector import GeminiFileSelector
from .storage import JsonStorage
from .config import Config

app = typer.Typer(help="AI文件选择器 - 基于自然语言查询的智能文件选择工具")

@app.command()
def scan(
    directory: Optional[Path] = typer.Argument(None, help="要扫描的目录"),
    full: bool = typer.Option(False, "--full", "-f", help="强制全量扫描"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细信息")
):
    """扫描目录并更新文件摘要"""
    scan_dir = directory or Config.DEFAULT_SCAN_DIR
    
    if not scan_dir.exists():
        typer.echo(f"错误: 目录 {scan_dir} 不存在")
        raise typer.Exit(1)
    
    scanner = IncrementalScanner(scan_dir)
    
    typer.echo(f"开始扫描目录: {scan_dir}")
    stats = scanner.scan_directory(force_full=full)
    
    typer.echo(f"\n扫描完成:")
    typer.echo(f"  处理文件: {stats['processed_files']}")
    typer.echo(f"  删除文件: {stats['removed_files']}")
    typer.echo(f"  总文件数: {stats['total_files']}")
    typer.echo(f"  耗时: {stats['elapsed_time']}秒")

@app.command()
def query(
    query_text: str = typer.Argument(..., help="自然语言查询"),
    directory: Optional[Path] = typer.Option(None, "--directory", "-d", help="指定扫描目录"),
    model: str = typer.Option(Config.DEFAULT_MODEL, "--model", "-m", help="LLM模型"),
    auto_scan: bool = typer.Option(True, "--auto-scan/--no-auto-scan", help="自动扫描变更")
):
    """基于自然语言查询选择相关文件"""
    
    scan_dir = directory or Config.DEFAULT_SCAN_DIR
    
    # 自动扫描变更
    if auto_scan:
        scanner = IncrementalScanner(scan_dir)
        stats = scanner.scan_directory()
        if stats['processed_files'] > 0:
            typer.echo(f"检测到 {stats['processed_files']} 个新/变更文件，已自动更新")
    
    # 获取所有文件
    storage = JsonStorage()
    files = storage.get_all_files()
    
    if not files:
        typer.echo("没有找到任何文件，请先运行 scan 命令")
        raise typer.Exit(1)
    
    typer.echo(f"正在分析 {len(files)} 个文件...")
    
    # 执行文件选择
    selector = GeminiFileSelector()
    result = selector.select_files(list(files.values()), query_text)
    
    # 显示结果
    typer.echo("\n" + "="*50)
    typer.echo("选择结果:")
    typer.echo("="*50)
    
    if result.selected_files:
        typer.echo(f"\n选择的文件 ({len(result.selected_files)} 个):")
        for i, file_path in enumerate(result.selected_files, 1):
            typer.echo(f"  {i}. {file_path}")
    else:
        typer.echo("\n未选择任何文件")
    
    typer.echo(f"\n选择理由:")
    typer.echo(result.reasoning)

@app.command()
def status(
    directory: Optional[Path] = typer.Argument(None, help="检查目录")
):
    """显示存储状态"""
    scan_dir = directory or Config.DEFAULT_SCAN_DIR
    
    storage = JsonStorage()
    stats = storage.get_storage_stats()
    
    typer.echo(f"存储状态:")
    typer.echo(f"  存储文件: {stats['storage_size_mb']:.2f} MB")
    typer.echo(f"  文件总数: {stats['total_files']}")
    typer.echo(f"  最后扫描: {stats['last_scan']}")
    typer.echo(f"  扫描目录: {scan_dir}")

@app.command()
def cleanup(
    yes: bool = typer.Option(False, "--yes", "-y", help="自动确认")
):
    """清理不存在的文件记录"""
    storage = JsonStorage()
    
    if not yes:
        typer.confirm("确定要清理不存在的文件记录吗？", abort=True)
    
    removed_count = storage.cleanup_storage()
    typer.echo(f"已清理 {removed_count} 个不存在的文件记录")

@app.command()
def test(
    model: str = typer.Option(Config.DEFAULT_MODEL, "--model", "-m", help="测试模型")
):
    """测试Gemini连接"""
    selector = GeminiFileSelector()
    
    typer.echo(f"正在测试Gemini模型: {Config.DEFAULT_MODEL}")
    
    if selector.test_connection():
        typer.echo("✅ 连接成功")
    else:
        typer.echo("❌ 连接失败")
        typer.echo("请确保:")
        typer.echo("  - 已设置 GEMINI_API_KEY 环境变量")
        typer.echo("  - 网络连接正常")

@app.command()
def config():
    """显示当前配置"""
    typer.echo("当前配置:")
    typer.echo(f"  存储路径: {Config.STORAGE_FILE}")
    typer.echo(f"  默认目录: {Config.DEFAULT_SCAN_DIR}")
    typer.echo(f"  支持格式: {', '.join(Config.SUPPORTED_EXTENSIONS)}")
    typer.echo(f"  默认模型: {Config.DEFAULT_MODEL}")
    
    api_key = os.getenv("OPENAI_API_KEY")
    typer.echo(f"  API密钥: {'已设置' if api_key else '未设置'}")

if __name__ == "__main__":
    app()