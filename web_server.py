#!/usr/bin/env python3
"""
LAN Messenger - Web Interface
Usage: python web_server.py
"""

import sys
import os
import json
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import time

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from network_manager import NetworkManager
from message_storage import MessageStorage
from audio_video import AudioVideoManager

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'lan_messenger_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Global variables
messenger_instance = None
current_username = None

class WebMessenger:
    def __init__(self, username):
        self.username = username
        self.storage = MessageStorage()
        self.network = NetworkManager(
            username=username,
            message_callback=self.handle_message,
            peer_callback=self.handle_peer_event
        )
        self.av_manager = AudioVideoManager()
        
        # Initialize audio/video if available
        self.audio_available = self.av_manager.initialize_audio()
        self.video_available = self.av_manager.initialize_video()
        
        self.av_manager.set_status_callback(self.handle_av_status)
    
    def start(self):
        """Start the messenger"""
        self.network.start()
        self.av_manager.start_control_listener(self.handle_av_control)
        
        # Emit initial status
        socketio.emit('status_update', {
            'username': self.username,
            'local_ip': self.network.local_ip,
            'audio_available': self.audio_available,
            'video_available': self.video_available
        })
    
    def stop(self):
        """Stop the messenger"""
        if self.network:
            self.network.stop()
        if self.av_manager:
            self.av_manager.cleanup()
    
    def handle_message(self, message, sender_ip):
        """Handle incoming messages"""
        msg_type = message.get('type', 'text')
        sender = message.get('from', 'Unknown')
        content = message.get('content', '')
        timestamp = message.get('timestamp', '')
        
        if msg_type == 'text':
            # Save message
            msg = self.storage.add_message('received', sender, content, self.username)
            
            # Emit to web clients
            socketio.emit('new_message', {
                'id': msg['id'],
                'type': 'received',
                'sender': sender,
                'sender_ip': sender_ip,
                'content': content,
                'timestamp': timestamp
            })
            
        elif msg_type == 'file':
            # Handle file transfer
            file_data = message.get('file_data')
            if file_data:
                filename = file_data.get('filename', 'unknown_file')
                file_content = file_data.get('data', '')
                
                file_info = self.storage.save_file(filename, file_content, sender)
                if file_info:
                    # Save file message
                    msg = self.storage.add_message('file_received', sender, 
                                                 f"File: {filename}", self.username, file_info)
                    
                    # Emit to web clients
                    socketio.emit('new_message', {
                        'id': msg['id'],
                        'type': 'file_received',
                        'sender': sender,
                        'sender_ip': sender_ip,
                        'content': f"File: {filename}",
                        'file_info': file_info,
                        'timestamp': timestamp
                    })
    
    def handle_peer_event(self, event, peer_ip, peer_username):
        """Handle peer join/leave events"""
        # Emit peer updates to web clients
        socketio.emit('peer_update', {
            'event': event,
            'ip': peer_ip,
            'username': peer_username,
            'peers': self.network.get_peers()
        })
    
    def handle_av_status(self, message):
        """Handle audio/video status messages"""
        socketio.emit('av_status', {'message': message})
    
    def handle_av_control(self, message, peer_ip):
        """Handle audio/video control messages"""
        socketio.emit('av_control', {
            'message': message,
            'peer_ip': peer_ip
        })

# Web routes
@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """Get current status"""
    if not messenger_instance:
        return jsonify({'error': 'Messenger not started'}), 400
    
    return jsonify({
        'username': messenger_instance.username,
        'local_ip': messenger_instance.network.local_ip,
        'peers': messenger_instance.network.get_peers(),
        'audio_available': messenger_instance.audio_available,
        'video_available': messenger_instance.video_available
    })

@app.route('/api/messages')
def api_messages():
    """Get message history"""
    if not messenger_instance:
        return jsonify({'error': 'Messenger not started'}), 400
    
    limit = request.args.get('limit', 50, type=int)
    messages = messenger_instance.storage.get_messages(limit)
    return jsonify({'messages': messages})

@app.route('/api/files')
def api_files():
    """Get file list"""
    if not messenger_instance:
        return jsonify({'error': 'Messenger not started'}), 400
    
    files = messenger_instance.storage.get_file_list()
    return jsonify({'files': files})

@app.route('/download/<filename>')
def download_file(filename):
    """Download a received file"""
    return send_from_directory('data/files', filename)

# Socket.IO events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    print(f"Web client connected: {request.sid}")
    
    if messenger_instance:
        # Send current status to newly connected client
        emit('status_update', {
            'username': messenger_instance.username,
            'local_ip': messenger_instance.network.local_ip,
            'peers': messenger_instance.network.get_peers(),
            'audio_available': messenger_instance.audio_available,
            'video_available': messenger_instance.video_available
        })

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Web client disconnected: {request.sid}")

@socketio.on('start_messenger')
def handle_start_messenger(data):
    """Start messenger with username"""
    global messenger_instance, current_username
    
    username = data.get('username', '').strip()
    if not username:
        emit('error', {'message': 'Username cannot be empty'})
        return
    
    if messenger_instance:
        messenger_instance.stop()
    
    try:
        current_username = username
        messenger_instance = WebMessenger(username)
        messenger_instance.start()
        
        emit('messenger_started', {
            'username': username,
            'local_ip': messenger_instance.network.local_ip
        })
        
    except Exception as e:
        emit('error', {'message': f'Failed to start messenger: {str(e)}'})

@socketio.on('send_message')
def handle_send_message(data):
    """Send a text message"""
    if not messenger_instance:
        emit('error', {'message': 'Messenger not started'})
        return
    
    peer_ip = data.get('peer_ip', '').strip()
    message = data.get('message', '').strip()
    
    if not peer_ip or not message:
        emit('error', {'message': 'Peer IP and message are required'})
        return
    
    # Check if peer exists
    peers = messenger_instance.network.get_peers()
    if peer_ip not in peers:
        emit('error', {'message': f'Peer {peer_ip} not found'})
        return
    
    # Send message
    success = messenger_instance.network.send_message(peer_ip, 'text', message)
    
    if success:
        # Save to storage
        peer_username = peers[peer_ip]['username']
        msg = messenger_instance.storage.add_message('sent', messenger_instance.username, message, peer_username)
        
        # Emit success with message info
        emit('message_sent', {
            'id': msg['id'],
            'peer_ip': peer_ip,
            'peer_username': peer_username,
            'message': message,
            'timestamp': msg['timestamp']
        })
    else:
        emit('error', {'message': 'Failed to send message'})

@socketio.on('send_file')
def handle_send_file(data):
    """Send a file"""
    if not messenger_instance:
        emit('error', {'message': 'Messenger not started'})
        return
    
    peer_ip = data.get('peer_ip', '').strip()
    filename = data.get('filename', '').strip()
    file_content_b64 = data.get('file_content', '')
    
    if not peer_ip or not filename or not file_content_b64:
        emit('error', {'message': 'Peer IP, filename, and file content are required'})
        return
    
    # Check if peer exists
    peers = messenger_instance.network.get_peers()
    if peer_ip not in peers:
        emit('error', {'message': f'Peer {peer_ip} not found'})
        return
    
    try:
        # Prepare file data
        file_data = {
            'filename': filename,
            'data': file_content_b64,
            'size': len(file_content_b64)
        }
        
        # Send file
        success = messenger_instance.network.send_message(
            peer_ip, 'file', f"File: {filename}", file_data
        )
        
        if success:
            # Save to storage
            peer_username = peers[peer_ip]['username']
            msg = messenger_instance.storage.add_message('file_sent', messenger_instance.username, 
                                                       f"File: {filename}", peer_username)
            
            # Emit success
            emit('file_sent', {
                'id': msg['id'],
                'peer_ip': peer_ip,
                'peer_username': peer_username,
                'filename': filename,
                'size': file_data['size'],
                'timestamp': msg['timestamp']
            })
        else:
            emit('error', {'message': 'Failed to send file'})
            
    except Exception as e:
        emit('error', {'message': f'Error processing file: {str(e)}'})

@socketio.on('start_audio_call')
def handle_start_audio_call(data):
    """Start audio call"""
    if not messenger_instance or not messenger_instance.audio_available:
        emit('error', {'message': 'Audio not available'})
        return
    
    peer_ip = data.get('peer_ip', '').strip()
    if not peer_ip:
        emit('error', {'message': 'Peer IP required'})
        return
    
    messenger_instance.av_manager.start_audio_call(peer_ip)

@socketio.on('start_video_call')
def handle_start_video_call(data):
    """Start video call"""
    if not messenger_instance or not messenger_instance.video_available:
        emit('error', {'message': 'Video not available'})
        return
    
    peer_ip = data.get('peer_ip', '').strip()
    if not peer_ip:
        emit('error', {'message': 'Peer IP required'})
        return
    
    messenger_instance.av_manager.start_video_call(peer_ip)

@socketio.on('end_audio_call')
def handle_end_audio_call():
    """End audio call"""
    if messenger_instance:
        messenger_instance.av_manager.end_audio_call()

@socketio.on('end_video_call')
def handle_end_video_call():
    """End video call"""
    if messenger_instance:
        messenger_instance.av_manager.end_video_call()


def main():
    """Main function"""
    print("🌐 LAN Messenger - Web Interface")
    print("=" * 50)
    print("Starting web server on http://localhost:5000")
    print("Open your browser and navigate to the URL above")
    print("Press Ctrl+C to stop")
    
    try:
        # Create templates directory if it doesn't exist
        os.makedirs('templates', exist_ok=True)
        
        # Start the web server
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
        
    except KeyboardInterrupt:
        print("\n\n👋 Stopping web server...")
        if messenger_instance:
            messenger_instance.stop()
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()