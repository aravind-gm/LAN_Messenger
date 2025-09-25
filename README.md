# 🌐 LAN Messenger

A Python-based local area network messenger with CLI and web interfaces, supporting text messaging, file transfer, and voice/video communication.

## ✨ Features

- **Peer Discovery**: Automatic discovery of peers on the local network using UDP broadcasts (port 50000)
- **Text Messaging**: Real-time messaging between peers using TCP (port 12345)
- **File Transfer**: Send and receive files with automatic saving to `data/files/`
- **Message History**: All messages saved to `data/messages.json`
- **Voice/Video Calls**: Audio and video communication (ports 13000-13002) if devices and dependencies are available
- **Dual Interface**: Both command-line and web browser interfaces
- **Cross-Platform**: Works on Windows with cmd.exe

## 🚀 Quick Start

### Prerequisites
- Python 3.7+ installed
- Network access on the local LAN
- Microphone and camera (optional, for audio/video features)

### Web Demo

A web demo version is available at:
- [lan-messenger.vercel.app](https://lan-messenger.vercel.app) (Add your actual Vercel URL after deployment)

⚠️ Note: The web version is for demonstration purposes only and lacks the full peer-to-peer functionality of the local version. See [VERCEL_DEPLOYMENT_GUIDE.md](VERCEL_DEPLOYMENT_GUIDE.md) for details.

### Installation

1. **Clone or download the project**:
   ```cmd
   cd C:\
   # Download/extract the LAN_Messenger folder
   ```

2. **Set up virtual environment**:
   ```cmd
   cd C:\LAN_Messenger
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```cmd
   pip install -r requirements.txt
   ```

### Usage

#### Command Line Interface
```cmd
cd C:\LAN_Messenger
venv\Scripts\activate
python main.py [username]
```

**Available Commands:**
- `help` - Show help information
- `status` - Show connection status and peers
- `peers` - List connected peers
- `chat <ip>` - Start chat with a peer by IP address
- `send <message>` - Send a message (when in chat)
- `file <path>` - Send a file to current chat peer
- `history [limit]` - Show message history
- `files` - List received files
- `audio <ip>` - Start audio call (if available)
- `video <ip>` - Start video call (if available)
- `clear` - Clear screen
- `exit` - Exit messenger

#### Web Interface (Local Version)
```cmd
cd C:\LAN_Messenger
venv\Scripts\activate
python web_server.py
```

Then open your browser to: `http://localhost:5000`

### Full-Featured Web Version (New!)
```cmd
cd C:\LAN_Messenger
venv\Scripts\activate
python web_full.py
```

Or simply run:
```cmd
run_web_full.bat
```

Then open your browser to: `http://localhost:5000`

This version includes:
- Real-time messaging with WebSockets
- File sharing capabilities
- Audio/video calling using WebRTC
- User presence indicators
- Works in any modern browser

## 🔧 Network Configuration

The messenger uses the following ports:

- **50000/UDP**: Peer discovery broadcasts
- **12345/TCP**: Text messaging and file transfer
- **13000/UDP**: Audio streaming
- **13001/UDP**: Video streaming  
- **13002/UDP**: Audio/video call control
- **5000/TCP**: Web interface (Flask server)

**Windows Firewall**: You may need to allow these ports through Windows Firewall for proper operation.

## 📁 Directory Structure

```
LAN_Messenger/
├── main.py                    # CLI interface
├── web_server.py              # Web interface (LAN only)
├── web_full.py                # Full-featured web version with WebSockets
├── network_manager.py         # Core networking
├── message_storage.py         # Message and file storage
├── audio_video.py             # Audio/video communication
├── requirements.txt           # Python dependencies
├── run_web_full.bat           # Script to run full web version
├── vercel.json                # Vercel deployment configuration
├── vercel_full.py             # Vercel entry point for full web version
├── templates/
│   ├── index.html             # Basic web UI template
│   └── full_index.html        # Full-featured web UI with WebRTC
├── api/
│   └── index.py               # Serverless API endpoints for Vercel
├── data/
│   ├── messages.json          # Message history
│   └── files/                 # Received files
├── vercel_deployment/         # Files for simple Vercel deployment
│   ├── app.py                 # Simplified app for Vercel
│   ├── vercel.json            # Vercel configuration
│   ├── requirements.txt       # Dependencies for Vercel
│   └── templates/             # Web templates for Vercel
│       └── index.html         # Landing page
├── .github/
│   └── workflows/             # GitHub Actions workflows
│       └── vercel-deploy.yml  # Automatic Vercel deployment
└── venv/                      # Virtual environment
```

## 🎯 Testing Instructions

1. **Start the messenger** on multiple computers in the same network
2. **Verify peer discovery**: Other users should appear in the peers list
3. **Test messaging**: Send text messages between peers
4. **Test file transfer**: Send files and verify they appear in `data/files/`
5. **Check message storage**: Verify messages are saved to `data/messages.json`
6. **Test audio/video**: Try voice and video calls if hardware is available

## 🔍 Troubleshooting

### Common Issues:

**Peers not appearing:**
- Check Windows Firewall settings
- Ensure all devices are on the same network/subnet
- Verify UDP port 50000 is not blocked

**Messages not sending:**
- Check TCP port 12345 connectivity
- Verify peer is still online (check peers list)

**Audio/video not working:**
- Install/check microphone and camera drivers
- Verify PyAudio and OpenCV dependencies installed correctly
- Check ports 13000-13002 are available

**Web interface issues:**
- Ensure Flask and Flask-SocketIO are installed
- Check port 5000 is not in use by other applications
- Try accessing via `http://127.0.0.1:5000` instead

## 📋 Dependencies

- **pyaudio**: Audio input/output (may require system audio drivers)
- **opencv-python**: Video capture and processing
- **numpy**: Numerical operations for video processing
- **flask**: Web framework for browser interface
- **flask-socketio**: Real-time web communication

## ⚠️ Security Notice

This is a demonstration project. For production use, consider adding:
- Message encryption
- User authentication
- Access control
- Input validation and sanitization
- Rate limiting

## 📜 License

This project is for educational and demonstration purposes.

---

**Enjoy chatting on your LAN! 🎉**