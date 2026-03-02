import json
import asyncio
from pathlib import Path
from typing import Any, Dict, Optional, Union
from dataclasses import dataclass
from config import config


# Simple command classes for the memory tool
@dataclass
class MemoryCommand:
    """Base class for memory commands."""
    path: str = ""

@dataclass
class ViewCommand(MemoryCommand):
    """Command to view memory contents."""
    pass

@dataclass
class CreateCommand(MemoryCommand):
    """Command to create a memory file."""
    pass

@dataclass
class StrReplaceCommand(MemoryCommand):
    """Command to replace content in a memory file."""
    old_str: str = ""
    new_str: str = ""

@dataclass
class InsertCommand(MemoryCommand):
    """Command to insert content into a memory file."""
    insert_line: int = 0
    text: str = ""

@dataclass
class DeleteCommand(MemoryCommand):
    """Command to delete a memory file."""
    pass

@dataclass
class RenameCommand(MemoryCommand):
    """Command to rename a memory file."""
    old_path: str = ""
    new_path: str = ""


class FilesystemMemoryTool:
    """A filesystem-based memory tool for persistent storage."""
    
    def __init__(self, storage_path: Optional[str] = None):
        self.storage_path = Path(storage_path or config.memory_storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.memory_file = self.storage_path / "memory.json"
        self._memory_data = self._load_memory()
    
    def _load_memory(self) -> Dict[str, Any]:
        """Load memory data from file."""
        if self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"files": {}, "user_info": {}}
        return {"files": {}, "user_info": {}}
    
    def _save_memory(self):
        """Save memory data to file."""
        try:
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self._memory_data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving memory: {e}")
    
    def view(self, command: ViewCommand) -> str:
        """View memory contents."""
        path = command.path.strip("/")
        
        if not path:
            # Return overview of memory
            files = list(self._memory_data.get("files", {}).keys())
            user_info = self._memory_data.get("user_info", {})
            
            result = "📚 Memory Contents:\n\n"
            if files:
                result += "📁 Files:\n"
                for file in files:
                    result += f"  • {file}\n"
                result += "\n"
            
            if user_info:
                result += "👤 User Information:\n"
                for key, value in user_info.items():
                    result += f"  • {key}: {value}\n"
            
            if not files and not user_info:
                result += "No memory stored yet."
            
            return result
        
        # View specific file
        if path in self._memory_data.get("files", {}):
            content = self._memory_data["files"][path]
            return f"📄 {path}:\n```\n{content}\n```"
        
        return f"❌ File '{path}' not found in memory."
    
    def create(self, command: CreateCommand) -> str:
        """Create a new memory file."""
        path = command.path.strip("/")
        
        if path in self._memory_data.get("files", {}):
            return f"❌ File '{path}' already exists."
        
        self._memory_data.setdefault("files", {})[path] = ""
        self._save_memory()
        return f"✅ File '{path}' created successfully."
    
    def str_replace(self, command: StrReplaceCommand) -> str:
        """Replace content in a memory file."""
        path = command.path.strip("/")
        
        if path not in self._memory_data.get("files", {}):
            return f"❌ File '{path}' not found."
        
        content = self._memory_data["files"][path]
        old_str = command.old_str
        new_str = command.new_str
        
        if old_str not in content:
            return f"❌ Text not found in file '{path}'."
        
        self._memory_data["files"][path] = content.replace(old_str, new_str)
        self._save_memory()
        return f"✅ File '{path}' has been updated."
    
    def insert(self, command: InsertCommand) -> str:
        """Insert content into a memory file."""
        path = command.path.strip("/")
        
        if path not in self._memory_data.get("files", {}):
            return f"❌ File '{path}' not found."
        
        content = self._memory_data["files"][path]
        lines = content.split('\n')
        
        insert_line = min(command.insert_line, len(lines))
        lines.insert(insert_line, command.text)
        
        self._memory_data["files"][path] = '\n'.join(lines)
        self._save_memory()
        return f"✅ Text inserted at line {insert_line} in '{path}'."
    
    def delete(self, command: DeleteCommand) -> str:
        """Delete a memory file."""
        path = command.path.strip("/")
        
        if path not in self._memory_data.get("files", {}):
            return f"❌ File '{path}' not found."
        
        del self._memory_data["files"][path]
        self._save_memory()
        return f"✅ File '{path}' deleted successfully."
    
    def rename(self, command: RenameCommand) -> str:
        """Rename a memory file."""
        old_path = command.old_path.strip("/")
        new_path = command.new_path.strip("/")
        
        if old_path not in self._memory_data.get("files", {}):
            return f"❌ File '{old_path}' not found."
        
        if new_path in self._memory_data.get("files", {}):
            return f"❌ File '{new_path}' already exists."
        
        self._memory_data["files"][new_path] = self._memory_data["files"][old_path]
        del self._memory_data["files"][old_path]
        self._save_memory()
        return f"✅ File renamed from '{old_path}' to '{new_path}'."
    
    def clear_all_memory(self) -> str:
        """Clear all memory."""
        self._memory_data = {"files": {}, "user_info": {}}
        self._save_memory()
        return "✅ All memory cleared."
    
    def store_user_info(self, key: str, value: str) -> str:
        """Store user information."""
        self._memory_data.setdefault("user_info", {})[key] = value
        self._save_memory()
        return f"✅ Stored: {key} = {value}"
    
    def get_user_info(self, key: Optional[str] = None) -> str:
        """Get user information."""
        user_info = self._memory_data.get("user_info", {})
        
        if key:
            return user_info.get(key, f"❌ No information stored for '{key}'.")
        
        if not user_info:
            return "No user information stored."
        
        result = "👤 User Information:\n"
        for k, v in user_info.items():
            result += f"  • {k}: {v}\n"
        return result


# Global memory instance
memory_tool = FilesystemMemoryTool()
