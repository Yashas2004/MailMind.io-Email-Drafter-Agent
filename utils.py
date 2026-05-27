"""Utility functions for Email Drafter Agent."""

import os
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def ensure_directory(path: str) -> bool:
    """Ensure a directory exists, create if necessary.
    
    Args:
        path: Directory path to ensure.
        
    Returns:
        True if successful, False otherwise.
    """
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Failed to create directory {path}: {str(e)}")
        return False


def get_timestamp() -> str:
    """Get current timestamp in standard format.
    
    Returns:
        Formatted timestamp string.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_file_size(bytes_size: int) -> str:
    """Format file size to human readable format.
    
    Args:
        bytes_size: Size in bytes.
        
    Returns:
        Formatted size string.
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024
    return f"{bytes_size:.2f} TB"


def validate_filename(filename: str, allowed_extensions: list = None) -> bool:
    """Validate filename for safety and allowed extensions.
    
    Args:
        filename: Filename to validate.
        allowed_extensions: List of allowed extensions (e.g., ['.txt', '.md']).
        
    Returns:
        True if valid, False otherwise.
    """
    # Check for dangerous characters
    dangerous_chars = ['/', '\\', '..', '\0']
    if any(char in filename for char in dangerous_chars):
        logger.warning(f"Dangerous characters in filename: {filename}")
        return False
    
    # Check extension if specified
    if allowed_extensions:
        _, ext = os.path.splitext(filename)
        if ext.lower() not in [e.lower() for e in allowed_extensions]:
            logger.warning(f"Invalid extension for filename: {filename}")
            return False
    
    return True


def get_file_info(filepath: str) -> dict:
    """Get information about a file.
    
    Args:
        filepath: Path to the file.
        
    Returns:
        Dictionary with file information.
    """
    try:
        path = Path(filepath)
        if not path.exists():
            return {"error": "File not found"}
        
        stat = path.stat()
        return {
            "path": str(path),
            "size": stat.st_size,
            "size_formatted": format_file_size(stat.st_size),
            "created": datetime.fromtimestamp(stat.st_ctime),
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "is_file": path.is_file(),
            "is_dir": path.is_dir(),
        }
    except Exception as e:
        logger.error(f"Error getting file info: {str(e)}")
        return {"error": str(e)}


def read_file_safe(filepath: str, max_size: int = 10_000_000) -> tuple[bool, str]:
    """Safely read a file with size limit.
    
    Args:
        filepath: Path to file.
        max_size: Maximum file size in bytes (default 10MB).
        
    Returns:
        Tuple of (success, content_or_error).
    """
    try:
        path = Path(filepath)
        
        if not path.exists():
            return False, "File not found"
        
        if path.stat().st_size > max_size:
            return False, f"File too large (max {format_file_size(max_size)})"
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return True, content
    except Exception as e:
        logger.error(f"Error reading file: {str(e)}")
        return False, str(e)


def list_files(directory: str, pattern: str = "*") -> list:
    """List files in a directory with optional pattern matching.
    
    Args:
        directory: Directory path.
        pattern: File pattern (e.g., '*.txt').
        
    Returns:
        List of file paths.
    """
    try:
        path = Path(directory)
        if not path.exists():
            return []
        
        return [str(f) for f in path.glob(pattern) if f.is_file()]
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        return []


def cleanup_old_files(directory: str, days: int = 30) -> int:
    """Remove files older than specified days.
    
    Args:
        directory: Directory path.
        days: Delete files older than this many days.
        
    Returns:
        Number of files deleted.
    """
    try:
        from datetime import timedelta
        
        path = Path(directory)
        if not path.exists():
            return 0
        
        cutoff = datetime.now() - timedelta(days=days)
        deleted_count = 0
        
        for file in path.glob("*"):
            if file.is_file():
                mtime = datetime.fromtimestamp(file.stat().st_mtime)
                if mtime < cutoff:
                    file.unlink()
                    deleted_count += 1
                    logger.info(f"Deleted old file: {file}")
        
        return deleted_count
    except Exception as e:
        logger.error(f"Error cleaning up files: {str(e)}")
        return 0
