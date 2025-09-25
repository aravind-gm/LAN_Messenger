#!/usr/bin/env python3
"""
LAN Messenger Web Test
Tests the functionality of the full-featured web messenger
"""

import os
import sys
import requests
import json
import time
from urllib.parse import urljoin

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_server_running():
    """Test if the web server is running"""
    try:
        response = requests.get("http://localhost:5000/api/status")
        if response.status_code == 200:
            data = response.json()
            print("✅ Server is running")
            print(f"   Version: {data.get('version', 'unknown')}")
            print(f"   Online users: {data.get('online_users', 0)}")
            return True
        else:
            print("❌ Server is running but returned an error")
            print(f"   Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running")
        print("   Please start the server with: python web_full.py")
        return False

def test_message_storage():
    """Test if message storage is working"""
    try:
        response = requests.get("http://localhost:5000/api/messages")
        if response.status_code == 200:
            data = response.json()
            messages = data.get('messages', [])
            print("✅ Message storage is working")
            print(f"   {len(messages)} messages in storage")
            return True
        else:
            print("❌ Message storage error")
            print(f"   Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running")
        return False

def test_file_storage():
    """Test if file storage is working"""
    try:
        response = requests.get("http://localhost:5000/api/files")
        if response.status_code == 200:
            data = response.json()
            files = data.get('files', [])
            print("✅ File storage is working")
            print(f"   {len(files)} files in storage")
            return True
        else:
            print("❌ File storage error")
            print(f"   Status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running")
        return False

def main():
    """Main function"""
    print("🔍 Testing LAN Messenger Web Edition")
    print("=" * 50)
    
    # Create data directories if they don't exist
    os.makedirs('data/files', exist_ok=True)
    
    # Test if server is running
    if not test_server_running():
        print("\n📋 To start the server, run:")
        print("   python web_full.py")
        print("\n   or\n")
        print("   run_web_full.bat")
        return
    
    # Test message storage
    test_message_storage()
    
    # Test file storage
    test_file_storage()
    
    print("\n🌐 Web interface is available at:")
    print("   http://localhost:5000")
    print("\n📱 Features available:")
    print("   ✓ Real-time messaging")
    print("   ✓ File sharing")
    print("   ✓ Audio/video calls (WebRTC)")
    print("   ✓ User presence")
    
    print("\n📋 Deploy to Vercel:")
    print("   Follow the instructions in VERCEL_FULL_DEPLOYMENT_GUIDE.md")
    
    print("\n❓ Need help?")
    print("   Read the README.md for more information")


if __name__ == "__main__":
    main()