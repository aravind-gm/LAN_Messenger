#!/usr/bin/env python3
"""
LAN Messenger - Web Version Server
A WebSocket-based implementation for browser clients
"""

import os
import sys
import json
import time
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit, join_room, leave_room
import base64
import threading

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import storage functionality
from message_storage import MessageStorage

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'lan_messenger_web_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=50 * 1024 * 1024)  # 50MB max buffer

# Global variables
connected_users = {}  # {user_id: {'username': str, 'sid': str, 'ip': str, 'last_seen': timestamp}}
rooms = {}  # {room_id: {'name': str, 'users': [user_ids]}}
storage = MessageStorage()

# Create data directories if they don't exist
os.makedirs('data/files', exist_ok=True)

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('full_index.html')

@app.route('/api/status')
def api_status():
    """Get current status"""
    return jsonify({
        'online_users': len(connected_users),
        'uptime': time.time(),
        'version': '2.0-web'
    })

@app.route('/api/messages')
def api_messages():
    """Get message history"""
    limit = request.args.get('limit', 50, type=int)
    messages = storage.get_messages(limit)
    return jsonify({'messages': messages})

@app.route('/api/files')
def api_files():
    """Get file list"""
    files = storage.get_file_list()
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
    emit('system_message', {'message': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    print(f"Web client disconnected: {request.sid}")
    
    # Find and remove the disconnected user
    user_id = None
    for uid, user_info in connected_users.items():
        if user_info['sid'] == request.sid:
            user_id = uid
            break
    
    if user_id:
        username = connected_users[user_id]['username']
        # Notify other users
        emit('user_left', {
            'user_id': user_id,
            'username': username
        }, broadcast=True, include_self=False)
        
        # Remove from connected users
        del connected_users[user_id]
        
        # Update user list for everyone
        emit_user_list()

@socketio.on('register_user')
def handle_register_user(data):
    """Register a new user"""
    username = data.get('username', '').strip()
    if not username:
        emit('error', {'message': 'Username cannot be empty'})
        return
    
    # Check for duplicate usernames
    for user_info in connected_users.values():
        if user_info['username'].lower() == username.lower():
            emit('error', {'message': 'Username already taken'})
            return
    
    # Create new user
    user_id = str(uuid.uuid4())
    connected_users[user_id] = {
        'username': username,
        'sid': request.sid,
        'ip': request.remote_addr or '127.0.0.1',
        'last_seen': time.time(),
        'status': 'online'
    }
    
    # Join the main room
    join_room('main')
    
    # Notify the user
    emit('registration_successful', {
        'user_id': user_id,
        'username': username,
        'timestamp': datetime.now().isoformat()
    })
    
    # Notify others
    emit('user_joined', {
        'user_id': user_id,
        'username': username
    }, broadcast=True, include_self=False)
    
    # Update user list for everyone
    emit_user_list()
    
    # Send welcome message
    emit('new_message', {
        'id': str(uuid.uuid4()),
        'type': 'system',
        'sender': 'System',
        'sender_id': 'system',
        'content': f'Welcome to LAN Messenger Web, {username}!',
        'timestamp': datetime.now().isoformat()
    })

@socketio.on('get_user_list')
def handle_get_user_list():
    """Send the user list to the requesting client"""
    emit_user_list(broadcast=False)

@socketio.on('send_message')
def handle_send_message(data):
    """Handle a new message"""
    user_id = data.get('user_id')
    recipient_id = data.get('recipient_id')
    content = data.get('content', '').strip()
    
    # Validate input
    if not user_id or not content:
        emit('error', {'message': 'User ID and message content are required'})
        return
    
    if user_id not in connected_users:
        emit('error', {'message': 'Invalid user ID'})
        return
    
    sender = connected_users[user_id]['username']
    timestamp = datetime.now().isoformat()
    message_id = str(uuid.uuid4())
    
    # Direct message or broadcast
    if recipient_id and recipient_id in connected_users:
        # Direct message
        recipient = connected_users[recipient_id]['username']
        
        # Save to storage
        msg = storage.add_message('sent', sender, content, recipient)
        
        # Create message object
        message = {
            'id': message_id,
            'type': 'private',
            'sender': sender,
            'sender_id': user_id,
            'recipient': recipient,
            'recipient_id': recipient_id,
            'content': content,
            'timestamp': timestamp
        }
        
        # Send to recipient
        emit('new_message', message, room=connected_users[recipient_id]['sid'])
        
        # Send to sender
        emit('message_sent', {
            'message_id': message_id,
            'recipient': recipient,
            'recipient_id': recipient_id,
            'content': content,
            'timestamp': timestamp
        })
    else:
        # Broadcast to all (public message)
        # Save to storage
        msg = storage.add_message('broadcast', sender, content, 'Everyone')
        
        # Create message object
        message = {
            'id': message_id,
            'type': 'public',
            'sender': sender,
            'sender_id': user_id,
            'content': content,
            'timestamp': timestamp
        }
        
        # Send to all connected clients
        emit('new_message', message, broadcast=True)

@socketio.on('send_file')
def handle_send_file(data):
    """Handle file transfer"""
    user_id = data.get('user_id')
    recipient_id = data.get('recipient_id')
    filename = data.get('filename', '').strip()
    file_data_b64 = data.get('file_data', '')
    
    # Validate input
    if not user_id or not filename or not file_data_b64:
        emit('error', {'message': 'User ID, filename and file data are required'})
        return
    
    if user_id not in connected_users:
        emit('error', {'message': 'Invalid user ID'})
        return
    
    try:
        # Decode file data
        file_data = base64.b64decode(file_data_b64)
        file_size = len(file_data)
        
        sender = connected_users[user_id]['username']
        timestamp = datetime.now().isoformat()
        
        # Save file to storage
        unique_filename = f"{int(time.time())}_{filename}"
        file_path = os.path.join('data/files', unique_filename)
        
        with open(file_path, 'wb') as f:
            f.write(file_data)
            
        # Create file info
        file_info = {
            'name': filename,
            'saved_name': unique_filename,
            'path': file_path,
            'size': file_size,
            'type': os.path.splitext(filename)[1],
            'uploaded_by': sender,
            'modified': timestamp,
        }
        
        message_id = str(uuid.uuid4())
        
        # Direct message or broadcast
        if recipient_id and recipient_id in connected_users:
            # Direct message
            recipient = connected_users[recipient_id]['username']
            
            # Save to storage
            msg = storage.add_message('file_sent', sender, f"File: {filename}", recipient, file_info)
            
            # Create message object
            message = {
                'id': message_id,
                'type': 'private_file',
                'sender': sender,
                'sender_id': user_id,
                'recipient': recipient,
                'recipient_id': recipient_id,
                'content': f"File: {filename}",
                'file_info': file_info,
                'timestamp': timestamp
            }
            
            # Send to recipient
            emit('new_message', message, room=connected_users[recipient_id]['sid'])
            
            # Send to sender
            emit('file_sent', {
                'message_id': message_id,
                'recipient': recipient,
                'recipient_id': recipient_id,
                'filename': filename,
                'size': file_size,
                'timestamp': timestamp
            })
        else:
            # Broadcast to all (public file)
            # Save to storage
            msg = storage.add_message('file_broadcast', sender, f"File: {filename}", 'Everyone', file_info)
            
            # Create message object
            message = {
                'id': message_id,
                'type': 'public_file',
                'sender': sender,
                'sender_id': user_id,
                'content': f"File: {filename}",
                'file_info': file_info,
                'timestamp': timestamp
            }
            
            # Send to all connected clients
            emit('new_message', message, broadcast=True)
        
    except Exception as e:
        emit('error', {'message': f'Error processing file: {str(e)}'})

# WebRTC signaling events
@socketio.on('webrtc_offer')
def handle_webrtc_offer(data):
    """Handle WebRTC offer"""
    target_id = data.get('target_id')
    if target_id and target_id in connected_users:
        # Forward offer to target
        emit('webrtc_offer', data, room=connected_users[target_id]['sid'])

@socketio.on('webrtc_answer')
def handle_webrtc_answer(data):
    """Handle WebRTC answer"""
    target_id = data.get('target_id')
    if target_id and target_id in connected_users:
        # Forward answer to target
        emit('webrtc_answer', data, room=connected_users[target_id]['sid'])

@socketio.on('webrtc_ice_candidate')
def handle_webrtc_ice_candidate(data):
    """Handle WebRTC ICE candidate"""
    target_id = data.get('target_id')
    if target_id and target_id in connected_users:
        # Forward ICE candidate to target
        emit('webrtc_ice_candidate', data, room=connected_users[target_id]['sid'])

@socketio.on('start_call')
def handle_start_call(data):
    """Handle call request"""
    user_id = data.get('user_id')
    target_id = data.get('target_id')
    call_type = data.get('type', 'audio')  # 'audio' or 'video'
    
    if user_id not in connected_users or target_id not in connected_users:
        emit('error', {'message': 'Invalid user or target'})
        return
    
    # Forward call request to target
    emit('call_request', {
        'caller_id': user_id,
        'caller_name': connected_users[user_id]['username'],
        'call_type': call_type
    }, room=connected_users[target_id]['sid'])
    
    # Notify caller that request was sent
    emit('call_outgoing', {
        'target_id': target_id,
        'target_name': connected_users[target_id]['username'],
        'call_type': call_type
    })

@socketio.on('call_response')
def handle_call_response(data):
    """Handle call response (accept/reject)"""
    user_id = data.get('user_id')
    caller_id = data.get('caller_id')
    accepted = data.get('accepted', False)
    
    if user_id not in connected_users or caller_id not in connected_users:
        emit('error', {'message': 'Invalid user or caller'})
        return
    
    # Forward response to caller
    emit('call_response', {
        'responder_id': user_id,
        'responder_name': connected_users[user_id]['username'],
        'accepted': accepted
    }, room=connected_users[caller_id]['sid'])

@socketio.on('end_call')
def handle_end_call(data):
    """Handle call end request"""
    user_id = data.get('user_id')
    target_id = data.get('target_id')
    
    if target_id and target_id in connected_users:
        # Notify target that call ended
        emit('call_ended', {
            'by_user_id': user_id,
            'by_username': connected_users[user_id]['username'] if user_id in connected_users else 'Unknown'
        }, room=connected_users[target_id]['sid'])

@socketio.on('heartbeat')
def handle_heartbeat(data):
    """Handle heartbeat to keep track of active users"""
    user_id = data.get('user_id')
    if user_id in connected_users:
        connected_users[user_id]['last_seen'] = time.time()

# Helper functions
def emit_user_list(broadcast=True):
    """Emit the current user list"""
    users = []
    for uid, user_info in connected_users.items():
        users.append({
            'id': uid,
            'username': user_info['username'],
            'status': user_info['status']
        })
    
    if broadcast:
        emit('user_list', {'users': users}, broadcast=True)
    else:
        emit('user_list', {'users': users})

def cleanup_inactive_users():
    """Remove inactive users"""
    while True:
        time.sleep(30)  # Check every 30 seconds
        current_time = time.time()
        inactive_users = []
        
        for user_id, user_info in connected_users.items():
            if current_time - user_info['last_seen'] > 60:  # 1 minute timeout
                inactive_users.append(user_id)
        
        for user_id in inactive_users:
            if user_id in connected_users:
                username = connected_users[user_id]['username']
                # Notify all users
                socketio.emit('user_left', {
                    'user_id': user_id,
                    'username': username,
                    'reason': 'timeout'
                }, broadcast=True)
                
                # Remove from connected users
                del connected_users[user_id]
        
        # Update user list if any changes
        if inactive_users:
            socketio.emit('user_list', {'users': [
                {'id': uid, 'username': user_info['username'], 'status': user_info['status']}
                for uid, user_info in connected_users.items()
            ]}, broadcast=True)

def main():
    """Main function"""
    print("🌐 LAN Messenger - Web Version Server")
    print("=" * 50)
    print("Starting web server on http://localhost:5000")
    print("Open your browser and navigate to the URL above")
    print("Press Ctrl+C to stop")
    
    try:
        # Create data directories if they don't exist
        os.makedirs('data/files', exist_ok=True)
        os.makedirs('templates', exist_ok=True)
        
        # Start cleanup thread
        threading.Thread(target=cleanup_inactive_users, daemon=True).start()
        
        # Start the web server
        socketio.run(app, host='0.0.0.0', port=5000, debug=False, allow_unsafe_werkzeug=True)
        
    except KeyboardInterrupt:
        print("\n\n👋 Stopping web server...")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()