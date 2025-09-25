#!/usr/bin/env python3
"""
Simple test of the network components
"""

import sys
import os
import time

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from network_manager import NetworkManager
from message_storage import MessageStorage

def test_basic_functionality():
    print("Testing LAN Messenger components...")
    
    # Test message storage
    print("\n1. Testing message storage...")
    storage = MessageStorage()
    
    # Add a test message
    msg = storage.add_message('test', 'TestUser', 'Hello World', 'TestRecipient')
    print(f"   Added message: {msg}")
    
    # Get messages
    messages = storage.get_messages(5)
    print(f"   Total messages: {len(messages)}")
    
    # Test network manager
    print("\n2. Testing network manager...")
    
    def message_callback(msg, sender_ip):
        print(f"   Received: {msg} from {sender_ip}")
    
    def peer_callback(event, ip, username):
        print(f"   Peer {event}: {username} ({ip})")
    
    network = NetworkManager("TestUser", message_callback, peer_callback)
    
    print(f"   Local IP: {network.local_ip}")
    print(f"   Discovery Port: {network.DISCOVERY_PORT}")
    print(f"   Message Port: {network.MESSAGE_PORT}")
    
    # Start network briefly
    print("\n3. Starting network services...")
    network.start()
    
    print("   Network started. Waiting 3 seconds...")
    time.sleep(3)
    
    print("   Stopping network...")
    network.stop()
    
    print("\n✅ Basic functionality test completed!")
    
    return True

if __name__ == "__main__":
    try:
        test_basic_functionality()
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()