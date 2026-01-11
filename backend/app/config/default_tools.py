"""
デフォルトツール定義
クライアントがtoolsパラメータを送信しない場合に使用
"""

DEFAULT_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Create or write content to a file at the specified path",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The file path where content should be written"
                    },
                    "content": {
                        "type": "string",
                        "description": "The content to write to the file"
                    }
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file at the specified path",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "The file path to read from"
                    }
                },
                "required": ["path"]
            }
        }
    }
]
