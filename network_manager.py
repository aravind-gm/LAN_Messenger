import socket
import json
import threading
import time
from datetime import datetime
import os

class NetworkManager:
    def __init__(self, username, message_callback=None, peer_callback=None):
        self.username = username
        self.peers = {}  # {ip: {'username': str, 'last_seen': timestamp}}
        self.message_callback = message_callback
        self.peer_callback = peer_callback
        
        # Network configuration
        self.DISCOVERY_PORT = 50000
        self.MESSAGE_PORT = 12345
        self.BROADCAST_INTERVAL = 5.0
        
        # Sockets
        self.discovery_socket = None
        self.message_socket = None
        self.running = False
        
        # Get local IP
        self.local_ip = self._get_local_ip()
        
    def _get_local_ip(self):
        """Get the local IP address"""
        try:
            # Create a dummy socket to get local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except:
            return "127.0.0.1"
    
    def start(self):
        """Start the network manager"""
        self.running = True
        
        # Start discovery service
        self._start_discovery()
        
        # Start message service
        self._start_message_server()
        
        # Start peer cleanup
        threading.Thread(target=self._cleanup_peers, daemon=True).start()
        
        print(f"Network manager started for user '{self.username}' on IP {self.local_ip}")
    
    def stop(self):
        """Stop the network manager"""
        self.running = False
        
        if self.discovery_socket:
            self.discovery_socket.close()
        if self.message_socket:
            self.message_socket.close()
    
    def _start_discovery(self):
        """Start UDP peer discovery"""
        try:
            # Create UDP socket for discovery
            self.discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.discovery_socket.bind(('', self.DISCOVERY_PORT))
            
            # Start discovery listener
            threading.Thread(target=self._discovery_listener, daemon=True).start()
            
            # Start discovery broadcaster
            threading.Thread(target=self._discovery_broadcaster, daemon=True).start()
            
        except Exception as e:
            print(f"Failed to start discovery service: {e}")
    
    def _discovery_listener(self):
        """Listen for peer discovery broadcasts"""
        while self.running:
            try:
                data, addr = self.discovery_socket.recvfrom(1024)
                message = json.loads(data.decode())
                
                if message.get('type') == 'discovery' and addr[0] != self.local_ip:
                    peer_ip = addr[0]
                    peer_username = message.get('username', 'Unknown')
                    
                    # Update peer info
                    old_peers = set(self.peers.keys())
                    self.peers[peer_ip] = {
                        'username': peer_username,
                        'last_seen': time.time()
                    }
                    new_peers = set(self.peers.keys())
                    
                    # Notify about new peer
                    if peer_ip not in old_peers and self.peer_callback:
                        self.peer_callback('joined', peer_ip, peer_username)
                        
            except Exception as e:
                if self.running:
                    print(f"Discovery listener error: {e}")
    
    def _discovery_broadcaster(self):
        """Broadcast discovery messages"""
        while self.running:
            try:
                message = json.dumps({
                    'type': 'discovery',
                    'username': self.username
                })
                
                # Broadcast to local network
                self.discovery_socket.sendto(
                    message.encode(),
                    ('<broadcast>', self.DISCOVERY_PORT)
                )
                
            except Exception as e:
                if self.running:
                    print(f"Discovery broadcast error: {e}")
            
            time.sleep(self.BROADCAST_INTERVAL)
    
    def _start_message_server(self):
        """Start TCP message server"""
        try:
            self.message_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.message_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.message_socket.bind(('', self.MESSAGE_PORT))
            self.message_socket.listen(5)
            
            threading.Thread(target=self._message_server, daemon=True).start()
            
        except Exception as e:
            print(f"Failed to start message server: {e}")
    
    def _message_server(self):
        """Handle incoming message connections"""
        while self.running:
            try:
                client_socket, addr = self.message_socket.accept()
                threading.Thread(
                    target=self._handle_message_client,
                    args=(client_socket, addr),
                    daemon=True
                ).start()
            except Exception as e:
                if self.running:
                    print(f"Message server error: {e}")
    
    def _handle_message_client(self, client_socket, addr):
        """Handle individual message client"""
        try:
            # Receive message length first
            length_data = client_socket.recv(4)
            if not length_data:
                return
            
            message_length = int.from_bytes(length_data, byteorder='big')
            
            # Receive the actual message
            message_data = b''
            while len(message_data) < message_length:
                chunk = client_socket.recv(min(message_length - len(message_data), 4096))
                if not chunk:
                    break
                message_data += chunk
            
            if len(message_data) == message_length:
                message = json.loads(message_data.decode())
                
                if self.message_callback:
                    self.message_callback(message, addr[0])
                
        except Exception as e:
            print(f"Error handling message client: {e}")
        finally:
            client_socket.close()
    
    def send_message(self, peer_ip, message_type, content, file_data=None):
        """Send a message to a peer"""
        try:
            message = {
                'type': message_type,
                'from': self.username,
                'timestamp': datetime.now().isoformat(),
                'content': content
            }
            
            if file_data:
                message['file_data'] = file_data
            
            message_json = json.dumps(message)
            message_bytes = message_json.encode()
            
            # Connect and send
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect((peer_ip, self.MESSAGE_PORT))
            
            # Send message length first, then message
            sock.send(len(message_bytes).to_bytes(4, byteorder='big'))
            sock.send(message_bytes)
            
            sock.close()
            return True
            
        except Exception as e:
            print(f"Failed to send message to {peer_ip}: {e}")
            return False
    
    def _cleanup_peers(self):
        """Remove inactive peers"""
        while self.running:
            current_time = time.time()
            inactive_peers = []
            
            for peer_ip, peer_info in self.peers.items():
                if current_time - peer_info['last_seen'] > 15:  # 15 seconds timeout
                    inactive_peers.append(peer_ip)
            
            for peer_ip in inactive_peers:
                peer_username = self.peers[peer_ip]['username']
                del self.peers[peer_ip]
                if self.peer_callback:
                    self.peer_callback('left', peer_ip, peer_username)
            
            time.sleep(5)
    
    def get_peers(self):
        """Get list of active peers"""
        return dict(self.peers)