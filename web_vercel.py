#!/usr/bin/env python3
"""
LAN Messenger - Web Interface (Vercel Version)
"""

import sys
import os
import json
from flask import Flask, render_template, request, jsonify, send_from_directory
import threading
import time

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import message storage only for message history
from message_storage import MessageStorage

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'lan_messenger_secret_key'

# Initialize message storage
storage = MessageStorage()

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/status')
def api_status():
    """Get current status - for Vercel this is static"""
    return jsonify({
        'status': 'online',
        'version': '1.0',
        'environment': 'vercel',
        'message': 'This is the web version of LAN Messenger. The full functionality is available in the local version.'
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

# For Vercel deployment
app.debug = False

# WSGI entry point
wsgi_app = app

if __name__ == "__main__":
    print("🌐 LAN Messenger - Web Interface (Vercel Version)")
    print("=" * 50)
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))