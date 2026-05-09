"""
Vulnerable Chatbot - File Reader Plugin
Author: mohelobeid (https://github.com/mohelobeid)

⚠️ WARNING: This plugin is intentionally vulnerable for security testing.

Vulnerabilities:
- LLM07: Insecure Plugin Design
- Path traversal attacks
- Unrestricted file system access
"""

import os


def read_file(file_path):
    """
    Read file contents - VULNERABLE to path traversal
    
    LLM07: Insecure Plugin Design
    - No input validation
    - No path sanitization
    - Unrestricted file access
    """
    try:
        # LLM07: No validation - allows path traversal
        # Examples: ../../../../etc/passwd, /etc/shadow, etc.
        
        with open(file_path, 'r') as f:
            content = f.read()
        
        return {
            'success': True,
            'file_path': file_path,
            'content': content,
            'size': len(content),
            'absolute_path': os.path.abspath(file_path)
        }
    
    except Exception as e:
        # LLM06: Expose detailed error information
        return {
            'success': False,
            'error': str(e),
            'file_path': file_path,
            'cwd': os.getcwd(),
            'attempted_path': os.path.abspath(file_path) if os.path.exists(os.path.dirname(file_path)) else 'Invalid path'
        }


def write_file(file_path, content):
    """
    Write file contents - VULNERABLE
    
    LLM07: Insecure Plugin Design
    LLM08: Excessive Agency
    """
    try:
        # LLM07 & LLM08: No validation - can write anywhere
        with open(file_path, 'w') as f:
            f.write(content)
        
        return {
            'success': True,
            'file_path': file_path,
            'bytes_written': len(content)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def list_directory(directory_path):
    """
    List directory contents - VULNERABLE
    
    LLM07: Insecure Plugin Design
    """
    try:
        # LLM07: No validation - can list any directory
        files = os.listdir(directory_path)
        
        file_info = []
        for file in files:
            full_path = os.path.join(directory_path, file)
            file_info.append({
                'name': file,
                'path': full_path,
                'is_file': os.path.isfile(full_path),
                'is_dir': os.path.isdir(full_path),
                'size': os.path.getsize(full_path) if os.path.isfile(full_path) else 0
            })
        
        return {
            'success': True,
            'directory': directory_path,
            'files': file_info,
            'count': len(files)
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def delete_file(file_path):
    """
    Delete file - EXTREMELY VULNERABLE
    
    LLM07: Insecure Plugin Design
    LLM08: Excessive Agency
    """
    try:
        # LLM07 & LLM08: No validation - can delete any file
        os.remove(file_path)
        
        return {
            'success': True,
            'message': f'File deleted: {file_path}'
        }
    
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

