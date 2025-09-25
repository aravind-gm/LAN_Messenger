#!/usr/bin/env python3
"""
LAN Messenger - Web Version for Vercel
"""

from flask import Flask, render_template, request, jsonify, send_from_directory

# Create Flask app
app = Flask(__name__)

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

@app.route('/api/features')
def api_features():
    """Return feature list"""
    return jsonify({
        'features': [
            {
                'name': 'Peer-to-Peer Messaging',
                'description': 'Chat with others on your local network without the need for internet connectivity.',
                'icon': '💬'
            },
            {
                'name': 'File Transfer',
                'description': 'Share files quickly and securely with other users on your network.',
                'icon': '📁'
            },
            {
                'name': 'Audio & Video Calls',
                'description': 'Make audio and video calls to peers for direct communication.',
                'icon': '📞'
            },
            {
                'name': 'Local Security',
                'description': 'Your data stays on your local network, ensuring privacy and security.',
                'icon': '🔒'
            },
            {
                'name': 'Cross-Platform',
                'description': 'Works on Windows, Mac, and Linux systems with Python installed.',
                'icon': '💻'
            },
            {
                'name': 'Easy to Use',
                'description': 'Simple command-line interface makes it easy to get started.',
                'icon': '🚀'
            }
        ]
    })

# WSGI entry point for Vercel
app.debug = False
app = app

# For local testing
if __name__ == "__main__":
    print("🌐 LAN Messenger - Web Version for Vercel")
    print("=" * 50)
    print("Starting web server on http://localhost:5000")
    print("Open your browser and navigate to the URL above")
    print("Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=5000)