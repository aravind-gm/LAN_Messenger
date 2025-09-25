import json
import os
import base64
from datetime import datetime
from pathlib import Path

class MessageStorage:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.messages_file = self.data_dir / "messages.json"
        self.files_dir = self.data_dir / "files"
        
        # Ensure directories exist
        self.data_dir.mkdir(exist_ok=True)
        self.files_dir.mkdir(exist_ok=True)
        
        # Initialize messages file if it doesn't exist
        if not self.messages_file.exists():
            self._save_messages([])
    
    def _load_messages(self):
        """Load messages from JSON file"""
        try:
            with open(self.messages_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    
    def _save_messages(self, messages):
        """Save messages to JSON file"""
        try:
            with open(self.messages_file, 'w', encoding='utf-8') as f:
                json.dump(messages, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving messages: {e}")
    
    def add_message(self, message_type, sender, content, recipient=None, file_info=None):
        """Add a new message to storage"""
        messages = self._load_messages()
        
        message = {
            'id': len(messages) + 1,
            'type': message_type,
            'sender': sender,
            'recipient': recipient,
            'content': content,
            'timestamp': datetime.now().isoformat(),
            'file_info': file_info
        }
        
        messages.append(message)
        self._save_messages(messages)
        
        return message
    
    def get_messages(self, limit=None):
        """Get messages, optionally limited to recent ones"""
        messages = self._load_messages()
        if limit:
            return messages[-limit:]
        return messages
    
    def get_messages_between(self, user1, user2, limit=None):
        """Get messages between two users"""
        messages = self._load_messages()
        filtered = []
        
        for msg in messages:
            if ((msg.get('sender') == user1 and msg.get('recipient') == user2) or
                (msg.get('sender') == user2 and msg.get('recipient') == user1)):
                filtered.append(msg)
        
        if limit:
            return filtered[-limit:]
        return filtered
    
    def save_file(self, filename, file_data_b64, sender):
        """Save a file received from peer"""
        try:
            # Decode base64 file data
            file_data = base64.b64decode(file_data_b64)
            
            # Create unique filename to avoid conflicts
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_filename = f"{timestamp}_{sender}_{filename}"
            file_path = self.files_dir / safe_filename
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            file_info = {
                'original_name': filename,
                'saved_name': safe_filename,
                'size': len(file_data),
                'sender': sender,
                'timestamp': datetime.now().isoformat(),
                'path': str(file_path)
            }
            
            return file_info
            
        except Exception as e:
            print(f"Error saving file: {e}")
            return None
    
    def load_file_for_sending(self, file_path):
        """Load a file for sending to peers"""
        try:
            file_path = Path(file_path)
            
            if not file_path.exists():
                return None
            
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            file_data_b64 = base64.b64encode(file_data).decode()
            
            return {
                'filename': file_path.name,
                'size': len(file_data),
                'data': file_data_b64
            }
            
        except Exception as e:
            print(f"Error loading file for sending: {e}")
            return None
    
    def get_file_list(self):
        """Get list of received files"""
        files = []
        
        try:
            for file_path in self.files_dir.iterdir():
                if file_path.is_file():
                    stat = file_path.stat()
                    files.append({
                        'name': file_path.name,
                        'size': stat.st_size,
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'path': str(file_path)
                    })
        except Exception as e:
            print(f"Error listing files: {e}")
        
        return files