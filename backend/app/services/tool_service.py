import os
import json
from typing import Dict, Any, List
from pathlib import Path

class ToolService:
    def __init__(self):
        # セキュリティ: 操作可能なディレクトリを制限
        self.allowed_paths = [
            "/tmp",
            "/app",
            "/var/tmp",
            os.getcwd()
        ]
    
    def _is_path_allowed(self, path: str) -> bool:
        """パスが許可されているかチェック"""
        abs_path = os.path.abspath(path)
        return any(abs_path.startswith(allowed) for allowed in self.allowed_paths)
    
    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """ツールを実行"""
        try:
            if tool_name == "str_replace_editor":
                return await self._handle_str_replace_editor(parameters)
            elif tool_name == "bash":
                return await self._handle_bash(parameters)
            else:
                return {
                    "error": f"Unknown tool: {tool_name}",
                    "success": False
                }
        except Exception as e:
            return {
                "error": str(e),
                "success": False
            }
    
    async def _handle_str_replace_editor(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """ファイル編集ツール"""
        command = params.get("command")
        path = params.get("path")
        
        if not path or not self._is_path_allowed(path):
            return {"error": "Invalid or unauthorized path", "success": False}
        
        if command == "view":
            return await self._view_file(path, params.get("view_range"))
        elif command == "create":
            return await self._create_file(path, params.get("file_text", ""))
        elif command == "str_replace":
            return await self._str_replace(path, params.get("old_str"), params.get("new_str"))
        else:
            return {"error": f"Unknown command: {command}", "success": False}
    
    async def _view_file(self, path: str, view_range: List[int] = None) -> Dict[str, Any]:
        """ファイル内容を表示"""
        try:
            if not os.path.exists(path):
                return {"error": "File not found", "success": False}
            
            with open(path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            if view_range and len(view_range) == 2:
                start, end = view_range
                lines = lines[start-1:end]
            
            return {
                "content": "".join(lines),
                "success": True
            }
        except Exception as e:
            return {"error": str(e), "success": False}
    
    async def _create_file(self, path: str, content: str) -> Dict[str, Any]:
        """ファイルを作成"""
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return {"success": True, "message": f"File created: {path}"}
        except Exception as e:
            return {"error": str(e), "success": False}
    
    async def _str_replace(self, path: str, old_str: str, new_str: str) -> Dict[str, Any]:
        """文字列置換"""
        try:
            if not os.path.exists(path):
                return {"error": "File not found", "success": False}
            
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if old_str not in content:
                return {"error": "String not found", "success": False}
            
            new_content = content.replace(old_str, new_str)
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return {"success": True, "message": "String replaced successfully"}
        except Exception as e:
            return {"error": str(e), "success": False}
    
    async def _handle_bash(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Bashコマンド実行（制限付き）"""
        command = params.get("command", "")
        
        # セキュリティ: 危険なコマンドを禁止
        dangerous_commands = ["rm -rf", "sudo", "chmod 777", "dd", "mkfs"]
        if any(dangerous in command for dangerous in dangerous_commands):
            return {"error": "Command not allowed", "success": False}
        
        try:
            import subprocess
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            
            return {
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "success": result.returncode == 0
            }
        except subprocess.TimeoutExpired:
            return {"error": "Command timeout", "success": False}
        except Exception as e:
            return {"error": str(e), "success": False}

# シングルトンインスタンス
tool_service = ToolService()
