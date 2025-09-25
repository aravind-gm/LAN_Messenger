#!/usr/bin/env python3
"""
LAN Messenger - Command Line Interface
Usage: python main.py
"""

import sys
import time
import threading
import os
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from network_manager import NetworkManager
from message_storage import MessageStorage
from audio_video import AudioVideoManager

class LANMessenger:
    def __init__(self, username):
        self.username = username
        self.storage = MessageStorage()
        self.network = NetworkManager(
            username=username,
            message_callback=self.handle_message,
            peer_callback=self.handle_peer_event
        )
        self.av_manager = AudioVideoManager()
        
        self.running = True
        self.current_chat_peer = None
        
        # Initialize audio/video if available
        self.audio_available = self.av_manager.initialize_audio()
        self.video_available = self.av_manager.initialize_video()
        
        self.av_manager.set_status_callback(self.handle_av_status)
    
    def start(self):
        """Start the messenger"""
        print(f"\\n🚀 LAN Messenger started for user: {self.username}")
        print(f"📡 Local IP: {self.network.local_ip}")
        print("📁 Data will be saved to: data/")
        print("=" * 60)
        
        # Start network services
        self.network.start()
        
        # Start audio/video control listener
        self.av_manager.start_control_listener(self.handle_av_control)
        
        # Show initial status
        self.show_status()
        
        # Start command interface
        self.command_loop()
    
    def stop(self):
        """Stop the messenger"""
        self.running = False
        self.network.stop()
        self.av_manager.cleanup()
        print("\\n👋 LAN Messenger stopped")
    
    def handle_message(self, message, sender_ip):
        """Handle incoming messages"""
        msg_type = message.get('type', 'text')
        sender = message.get('from', 'Unknown')
        content = message.get('content', '')
        timestamp = message.get('timestamp', '')
        
        if msg_type == 'text':
            # Save message
            self.storage.add_message('received', sender, content, self.username)
            
            # Display message
            print(f"\\n📨 Message from {sender} ({sender_ip}):")
            print(f"   {content}")
            print(f"   ({timestamp})")
            
        elif msg_type == 'file':
            # Handle file transfer
            file_data = message.get('file_data')
            if file_data:
                filename = file_data.get('filename', 'unknown_file')
                file_content = file_data.get('data', '')
                
                file_info = self.storage.save_file(filename, file_content, sender)
                if file_info:
                    # Save file message
                    self.storage.add_message('file_received', sender, 
                                           f"File: {filename}", self.username, file_info)
                    
                    print(f"\\n📁 File received from {sender} ({sender_ip}):")
                    print(f"   📄 {filename} ({file_info['size']} bytes)")
                    print(f"   💾 Saved as: {file_info['saved_name']}")
        
        self.show_prompt()
    
    def handle_peer_event(self, event, peer_ip, peer_username):
        """Handle peer join/leave events"""
        if event == 'joined':
            print(f"\\n✅ {peer_username} ({peer_ip}) joined the network")
        elif event == 'left':
            print(f"\\n❌ {peer_username} ({peer_ip}) left the network")
        
        self.show_prompt()
    
    def handle_av_status(self, message):
        """Handle audio/video status messages"""
        print(f"\\n🎵🎥 {message}")
        self.show_prompt()
    
    def handle_av_control(self, message, peer_ip):
        """Handle audio/video control messages"""
        msg_type = message.get('type')
        
        if msg_type == 'audio_call_request':
            print(f"\\n📞 Incoming audio call from {peer_ip}")
            print("Type 'accept_audio' to accept or 'reject_audio' to reject")
        elif msg_type == 'video_call_request':
            print(f"\\n📹 Incoming video call from {peer_ip}")
            print("Type 'accept_video' to accept or 'reject_video' to reject")
        elif msg_type == 'audio_call_accept':
            print(f"\\n📞 Audio call accepted by {peer_ip}")
        elif msg_type == 'video_call_accept':
            print(f"\\n📹 Video call accepted by {peer_ip}")
        elif msg_type == 'audio_call_end':
            print(f"\\n📞 Audio call ended by {peer_ip}")
        elif msg_type == 'video_call_end':
            print(f"\\n📹 Video call ended by {peer_ip}")
        
        self.show_prompt()
    
    def show_status(self):
        """Show current status"""
        peers = self.network.get_peers()
        
        print(f"\\n📊 Status:")
        print(f"   👤 Username: {self.username}")
        print(f"   🌐 Local IP: {self.network.local_ip}")
        print(f"   👥 Connected peers: {len(peers)}")
        
        if peers:
            for ip, info in peers.items():
                print(f"      • {info['username']} ({ip})")
        
        print(f"   🎵 Audio: {'✅ Available' if self.audio_available else '❌ Not available'}")
        print(f"   🎥 Video: {'✅ Available' if self.video_available else '❌ Not available'}")
    
    def show_help(self):
        """Show help information"""
        print("\n📖 LAN Messenger Commands:")
        print("   help              - Show this help")
        print("   status            - Show connection status")
        print("   peers             - List connected peers")
        print("   chat <ip>         - Start chat with peer IP")
        print("   send <message>    - Send message (when in chat)")
        print("   file <path>       - Send file to current chat peer")
        print("   history [limit]   - Show message history")
        print("   files             - List received files")
        
        if self.audio_available:
            print("   audio <ip>        - Start audio call")
            print("   accept_audio      - Accept incoming audio call")
            print("   end_audio         - End audio call")
        
        if self.video_available:
            print("   video <ip>        - Start video call")
            print("   accept_video      - Accept incoming video call")
            print("   end_video         - End video call")
        
        print("   clear             - Clear screen")
        print("   exit              - Exit messenger")
    
    def show_prompt(self):
        """Show command prompt"""
        if self.current_chat_peer:
            peer_info = self.network.peers.get(self.current_chat_peer)
            peer_name = peer_info['username'] if peer_info else self.current_chat_peer
            print(f"\n[💬 {peer_name}] ", end="", flush=True)
        else:
            print(f"\n[{self.username}] ", end="", flush=True)
    
    def command_loop(self):
        """Main command loop"""
        self.show_help()
        
        while self.running:
            try:
                self.show_prompt()
                command = input().strip()
                
                if not command:
                    continue
                
                # Parse command
                parts = command.split(' ', 1)
                cmd = parts[0].lower()
                args = parts[1] if len(parts) > 1 else ''
                
                # Handle commands
                if cmd == 'help':
                    self.show_help()
                
                elif cmd == 'status':
                    self.show_status()
                
                elif cmd == 'peers':
                    self.list_peers()
                
                elif cmd == 'chat':
                    self.start_chat(args)
                
                elif cmd == 'send':
                    self.send_message(args)
                
                elif cmd == 'file':
                    self.send_file(args)
                
                elif cmd == 'history':
                    limit = int(args) if args.isdigit() else None
                    self.show_history(limit)
                
                elif cmd == 'files':
                    self.list_files()
                
                elif cmd == 'audio' and self.audio_available:
                    self.start_audio_call(args)
                
                elif cmd == 'accept_audio' and self.audio_available:
                    self.accept_audio_call()
                
                elif cmd == 'end_audio' and self.audio_available:
                    self.end_audio_call()
                
                elif cmd == 'video' and self.video_available:
                    self.start_video_call(args)
                
                elif cmd == 'accept_video' and self.video_available:
                    self.accept_video_call()
                
                elif cmd == 'end_video' and self.video_available:
                    self.end_video_call()
                
                elif cmd == 'clear':
                    os.system('cls' if os.name == 'nt' else 'clear')
                
                elif cmd == 'exit':
                    break
                
                else:
                    # If in chat mode and not a command, treat as message
                    if self.current_chat_peer and command:
                        self.send_message(command)
                    else:
                        print("❓ Unknown command. Type 'help' for available commands.")
            
            except KeyboardInterrupt:
                break
            except EOFError:
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
        
        self.stop()
    
    def list_peers(self):
        """List connected peers"""
        peers = self.network.get_peers()
        
        if not peers:
            print("\n👥 No peers connected")
            return
        
        print(f"\n👥 Connected peers ({len(peers)}):")
        for ip, info in peers.items():
            print(f"   • {info['username']} ({ip})")
    
    def start_chat(self, peer_ip):
        """Start chat with a peer"""
        if not peer_ip:
            print(\"❌ Please specify peer IP address\")
            return
        
        peers = self.network.get_peers()
        if peer_ip not in peers:
            print(f"❌ Peer {peer_ip} not found")
            return
        
        self.current_chat_peer = peer_ip
        peer_name = peers[peer_ip]['username']
        print(f\"\\n💬 Started chat with {peer_name} ({peer_ip})\")
        print(\"Type messages to send, or 'exit' to end chat\")
    
    def send_message(self, message):
        \"\"\"Send a text message\"\"\"
        if not self.current_chat_peer:
            print(\"❌ No active chat. Use 'chat <ip>' first\")
            return
        
        if not message:
            print(\"❌ Message cannot be empty\")
            return
        
        # Send message
        success = self.network.send_message(self.current_chat_peer, 'text', message)
        
        if success:
            # Save to storage
            peer_info = self.network.peers.get(self.current_chat_peer)
            recipient = peer_info['username'] if peer_info else self.current_chat_peer
            
            self.storage.add_message('sent', self.username, message, recipient)
            print(f\"✅ Message sent to {recipient}\")
        else:
            print(\"❌ Failed to send message\")
    
    def send_file(self, file_path):
        \"\"\"Send a file\"\"\"
        if not self.current_chat_peer:
            print(\"❌ No active chat. Use 'chat <ip>' first\")
            return
        
        if not file_path:
            print(\"❌ Please specify file path\")
            return
        
        # Load file
        file_data = self.storage.load_file_for_sending(file_path)
        if not file_data:
            print(\"❌ Failed to load file\")
            return
        
        # Send file
        success = self.network.send_message(
            self.current_chat_peer, 'file', 
            f\"File: {file_data['filename']}\", 
            file_data
        )
        
        if success:
            # Save to storage
            peer_info = self.network.peers.get(self.current_chat_peer)
            recipient = peer_info['username'] if peer_info else self.current_chat_peer
            
            self.storage.add_message('file_sent', self.username, 
                                   f\"File: {file_data['filename']}\", recipient)
            
            print(f\"✅ File sent to {recipient}: {file_data['filename']} ({file_data['size']} bytes)\")
        else:
            print(\"❌ Failed to send file\")
    
    def show_history(self, limit=20):
        \"\"\"Show message history\"\"\"
        messages = self.storage.get_messages(limit)
        
        if not messages:
            print(\"\\n📝 No message history\")
            return
        
        print(f\"\\n📝 Message History (last {len(messages)} messages):\")
        print(\"-\" * 60)
        
        for msg in messages:
            timestamp = msg.get('timestamp', '')[:19]  # Remove milliseconds
            msg_type = msg.get('type', 'text')
            sender = msg.get('sender', 'Unknown')
            content = msg.get('content', '')
            
            if msg_type in ['sent', 'file_sent']:
                recipient = msg.get('recipient', 'Unknown')
                print(f\"[{timestamp}] {sender} → {recipient}: {content}\")
            else:
                print(f\"[{timestamp}] {sender}: {content}\")
    
    def list_files(self):
        \"\"\"List received files\"\"\"
        files = self.storage.get_file_list()
        
        if not files:
            print(\"\\n📁 No files received\")
            return
        
        print(f\"\\n📁 Received Files ({len(files)}):\")
        print(\"-\" * 60)
        
        for file_info in files:
            name = file_info['name']
            size = file_info['size']
            modified = file_info['modified'][:19]  # Remove milliseconds
            print(f\"📄 {name} ({size} bytes) - {modified}\")
    
    def start_audio_call(self, peer_ip):
        \"\"\"Start audio call\"\"\"
        if not peer_ip:
            print(\"❌ Please specify peer IP address\")
            return
        
        self.av_manager.start_audio_call(peer_ip)
    
    def accept_audio_call(self):
        \"\"\"Accept audio call\"\"\"
        # This is simplified - in real implementation, track the calling peer
        print(\"📞 Accepting audio call...\")
        # Would need to track which peer is calling
    
    def end_audio_call(self):
        \"\"\"End audio call\"\"\"
        self.av_manager.end_audio_call()
    
    def start_video_call(self, peer_ip):
        \"\"\"Start video call\"\"\"
        if not peer_ip:
            print(\"❌ Please specify peer IP address\")
            return
        
        self.av_manager.start_video_call(peer_ip)
    
    def accept_video_call(self):
        \"\"\"Accept video call\"\"\"
        print(\"📹 Accepting video call...\")
        # Would need to track which peer is calling
    
    def end_video_call(self):
        \"\"\"End video call\"\"\"
        self.av_manager.end_video_call()

def main():
    \"\"\"Main function\"\"\"
    print(\"🌐 LAN Messenger - Command Line Interface\")
    print(\"\" * 50)
    
    # Get username
    if len(sys.argv) > 1:
        username = sys.argv[1]
    else:
        username = input(\"Enter your username: \").strip()
    
    if not username:
        print(\"❌ Username cannot be empty\")
        return
    
    # Create and start messenger
    try:
        messenger = LANMessenger(username)
        messenger.start()
    except KeyboardInterrupt:
        print(\"\\n\\n👋 Goodbye!\")
    except Exception as e:
        print(f\"\\n❌ Fatal error: {e}\")

if __name__ == \"__main__\":
    main()