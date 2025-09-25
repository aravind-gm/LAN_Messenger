import socket
import threading
import time
import json
import base64
try:
    import pyaudio
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    print("PyAudio not available - audio features disabled")

try:
    import cv2
    import numpy as np
    VIDEO_AVAILABLE = True
except ImportError:
    VIDEO_AVAILABLE = False
    print("OpenCV not available - video features disabled")

class AudioVideoManager:
    def __init__(self):
        self.AUDIO_PORT = 13000
        self.VIDEO_PORT = 13001
        self.CONTROL_PORT = 13002
        
        # Audio configuration
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16 if AUDIO_AVAILABLE else None
        self.CHANNELS = 1
        self.RATE = 44100
        
        # Video configuration
        self.VIDEO_WIDTH = 640
        self.VIDEO_HEIGHT = 480
        self.VIDEO_FPS = 15
        
        # State
        self.audio_streaming = False
        self.video_streaming = False
        self.receiving_audio = False
        self.receiving_video = False
        
        # Sockets and devices
        self.audio_socket = None
        self.video_socket = None
        self.control_socket = None
        self.pyaudio_instance = None
        self.camera = None
        
        # Streams
        self.audio_input_stream = None
        self.audio_output_stream = None
        
        # Callbacks
        self.status_callback = None
    
    def set_status_callback(self, callback):
        """Set callback for status updates"""
        self.status_callback = callback
    
    def _notify_status(self, message):
        """Notify status change"""
        if self.status_callback:
            self.status_callback(message)
        else:
            print(message)
    
    def initialize_audio(self):
        """Initialize audio system"""
        if not AUDIO_AVAILABLE:
            self._notify_status("Audio not available - PyAudio not installed")
            return False
        
        try:
            self.pyaudio_instance = pyaudio.PyAudio()
            
            # Test audio input
            self.audio_input_stream = self.pyaudio_instance.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK
            )
            
            # Test audio output
            self.audio_output_stream = self.pyaudio_instance.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                output=True,
                frames_per_buffer=self.CHUNK
            )
            
            self.audio_input_stream.close()
            self.audio_output_stream.close()
            self.audio_input_stream = None
            self.audio_output_stream = None
            
            self._notify_status("Audio system initialized")
            return True
            
        except Exception as e:
            self._notify_status(f"Failed to initialize audio: {e}")
            return False
    
    def initialize_video(self):
        """Initialize video system"""
        if not VIDEO_AVAILABLE:
            self._notify_status("Video not available - OpenCV not installed")
            return False
        
        try:
            # Try to initialize camera
            self.camera = cv2.VideoCapture(0)
            
            if not self.camera.isOpened():
                self._notify_status("No camera available")
                return False
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.VIDEO_WIDTH)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.VIDEO_HEIGHT)
            self.camera.set(cv2.CAP_PROP_FPS, self.VIDEO_FPS)
            
            # Test camera
            ret, frame = self.camera.read()
            if not ret:
                self._notify_status("Camera test failed")
                self.camera.release()
                self.camera = None
                return False
            
            self.camera.release()
            self.camera = None
            self._notify_status("Video system initialized")
            return True
            
        except Exception as e:
            self._notify_status(f"Failed to initialize video: {e}")
            return False
    
    def start_audio_call(self, peer_ip):
        """Start audio call with peer"""
        if not AUDIO_AVAILABLE or self.audio_streaming:
            return False
        
        try:
            # Send call request
            self._send_control_message(peer_ip, "audio_call_request")
            self._notify_status(f"Audio call requested to {peer_ip}")
            return True
            
        except Exception as e:
            self._notify_status(f"Failed to start audio call: {e}")
            return False
    
    def start_video_call(self, peer_ip):
        """Start video call with peer"""
        if not VIDEO_AVAILABLE or self.video_streaming:
            return False
        
        try:
            # Send call request
            self._send_control_message(peer_ip, "video_call_request")
            self._notify_status(f"Video call requested to {peer_ip}")
            return True
            
        except Exception as e:
            self._notify_status(f"Failed to start video call: {e}")
            return False
    
    def accept_audio_call(self, peer_ip):
        """Accept incoming audio call"""
        try:
            self._send_control_message(peer_ip, "audio_call_accept")
            self._start_audio_streaming(peer_ip)
            return True
        except Exception as e:
            self._notify_status(f"Failed to accept audio call: {e}")
            return False
    
    def accept_video_call(self, peer_ip):
        """Accept incoming video call"""
        try:
            self._send_control_message(peer_ip, "video_call_accept")
            self._start_video_streaming(peer_ip)
            return True
        except Exception as e:
            self._notify_status(f"Failed to accept video call: {e}")
            return False
    
    def end_audio_call(self, peer_ip=None):
        """End audio call"""
        if peer_ip:
            self._send_control_message(peer_ip, "audio_call_end")
        self._stop_audio_streaming()
    
    def end_video_call(self, peer_ip=None):
        """End video call"""
        if peer_ip:
            self._send_control_message(peer_ip, "video_call_end")
        self._stop_video_streaming()
    
    def _send_control_message(self, peer_ip, message_type, data=None):
        """Send control message to peer"""
        try:
            message = {
                "type": message_type,
                "timestamp": time.time()
            }
            if data:
                message["data"] = data
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(json.dumps(message).encode(), (peer_ip, self.CONTROL_PORT))
            sock.close()
            
        except Exception as e:
            self._notify_status(f"Failed to send control message: {e}")
    
    def start_control_listener(self, call_callback=None):
        """Start listening for control messages"""
        try:
            self.control_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.control_socket.bind(('', self.CONTROL_PORT))
            
            def control_listener():
                while True:
                    try:
                        data, addr = self.control_socket.recvfrom(1024)
                        message = json.loads(data.decode())
                        
                        if call_callback:
                            call_callback(message, addr[0])
                        else:
                            self._handle_control_message(message, addr[0])
                            
                    except Exception as e:
                        self._notify_status(f"Control listener error: {e}")
            
            threading.Thread(target=control_listener, daemon=True).start()
            self._notify_status("Control listener started")
            
        except Exception as e:
            self._notify_status(f"Failed to start control listener: {e}")
    
    def _handle_control_message(self, message, peer_ip):
        """Handle incoming control messages"""
        msg_type = message.get("type")
        
        if msg_type == "audio_call_request":
            self._notify_status(f"Incoming audio call from {peer_ip}")
        elif msg_type == "video_call_request":
            self._notify_status(f"Incoming video call from {peer_ip}")
        elif msg_type == "audio_call_accept":
            self._start_audio_streaming(peer_ip)
        elif msg_type == "video_call_accept":
            self._start_video_streaming(peer_ip)
        elif msg_type == "audio_call_end":
            self._stop_audio_streaming()
        elif msg_type == "video_call_end":
            self._stop_video_streaming()
    
    def _start_audio_streaming(self, peer_ip):
        """Start audio streaming"""
        if not AUDIO_AVAILABLE or self.audio_streaming:
            return
        
        self.audio_streaming = True
        self._notify_status(f"Starting audio streaming with {peer_ip}")
        
        # Initialize audio streams
        self.pyaudio_instance = pyaudio.PyAudio()
        
        self.audio_input_stream = self.pyaudio_instance.open(
            format=self.FORMAT,
            channels=self.CHANNELS,
            rate=self.RATE,
            input=True,
            frames_per_buffer=self.CHUNK
        )
        
        self.audio_output_stream = self.pyaudio_instance.open(
            format=self.FORMAT,
            channels=self.CHANNELS,
            rate=self.RATE,
            output=True,
            frames_per_buffer=self.CHUNK
        )
        
        # Start audio sender and receiver
        threading.Thread(target=self._audio_sender, args=(peer_ip,), daemon=True).start()
        threading.Thread(target=self._audio_receiver, daemon=True).start()
    
    def _start_video_streaming(self, peer_ip):
        """Start video streaming"""
        if not VIDEO_AVAILABLE or self.video_streaming:
            return
        
        self.video_streaming = True
        self._notify_status(f"Starting video streaming with {peer_ip}")
        
        # Initialize camera
        self.camera = cv2.VideoCapture(0)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.VIDEO_WIDTH)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.VIDEO_HEIGHT)
        
        # Start video sender and receiver
        threading.Thread(target=self._video_sender, args=(peer_ip,), daemon=True).start()
        threading.Thread(target=self._video_receiver, daemon=True).start()
    
    def _stop_audio_streaming(self):
        """Stop audio streaming"""
        self.audio_streaming = False
        
        if self.audio_input_stream:
            self.audio_input_stream.close()
            self.audio_input_stream = None
        
        if self.audio_output_stream:
            self.audio_output_stream.close()
            self.audio_output_stream = None
        
        if self.pyaudio_instance:
            self.pyaudio_instance.terminate()
            self.pyaudio_instance = None
        
        self._notify_status("Audio streaming stopped")
    
    def _stop_video_streaming(self):
        """Stop video streaming"""
        self.video_streaming = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        cv2.destroyAllWindows()
        self._notify_status("Video streaming stopped")
    
    def _audio_sender(self, peer_ip):
        """Send audio data to peer"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        while self.audio_streaming:
            try:
                data = self.audio_input_stream.read(self.CHUNK, exception_on_overflow=False)
                sock.sendto(data, (peer_ip, self.AUDIO_PORT))
            except Exception as e:
                if self.audio_streaming:
                    self._notify_status(f"Audio sender error: {e}")
                break
        
        sock.close()
    
    def _audio_receiver(self):
        """Receive audio data from peer"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('', self.AUDIO_PORT))
        
        while self.audio_streaming:
            try:
                data, addr = sock.recvfrom(4096)
                self.audio_output_stream.write(data)
            except Exception as e:
                if self.audio_streaming:
                    self._notify_status(f"Audio receiver error: {e}")
                break
        
        sock.close()
    
    def _video_sender(self, peer_ip):
        """Send video data to peer"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        while self.video_streaming:
            try:
                ret, frame = self.camera.read()
                if ret:
                    # Resize frame
                    frame = cv2.resize(frame, (self.VIDEO_WIDTH, self.VIDEO_HEIGHT))
                    
                    # Encode frame
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 50])
                    frame_data = base64.b64encode(buffer).decode()
                    
                    # Split large frames into chunks
                    chunk_size = 60000
                    for i in range(0, len(frame_data), chunk_size):
                        chunk = frame_data[i:i+chunk_size]
                        packet = {
                            "chunk": chunk,
                            "chunk_id": i // chunk_size,
                            "total_chunks": (len(frame_data) + chunk_size - 1) // chunk_size
                        }
                        sock.sendto(json.dumps(packet).encode(), (peer_ip, self.VIDEO_PORT))
                
                time.sleep(1.0 / self.VIDEO_FPS)
                
            except Exception as e:
                if self.video_streaming:
                    self._notify_status(f"Video sender error: {e}")
                break
        
        sock.close()
    
    def _video_receiver(self):
        """Receive video data from peer"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(('', self.VIDEO_PORT))
        
        frame_buffer = {}
        
        while self.video_streaming:
            try:
                data, addr = sock.recvfrom(65536)
                packet = json.loads(data.decode())
                
                chunk_id = packet["chunk_id"]
                total_chunks = packet["total_chunks"]
                
                # Store chunk
                frame_buffer[chunk_id] = packet["chunk"]
                
                # Check if we have all chunks
                if len(frame_buffer) == total_chunks:
                    # Reconstruct frame
                    frame_data = ""
                    for i in range(total_chunks):
                        frame_data += frame_buffer[i]
                    
                    # Decode and display frame
                    try:
                        img_data = base64.b64decode(frame_data)
                        nparr = np.frombuffer(img_data, np.uint8)
                        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                        
                        if frame is not None:
                            cv2.imshow(f'Video from {addr[0]}', frame)
                            cv2.waitKey(1)
                    except:
                        pass
                    
                    # Clear buffer
                    frame_buffer.clear()
                
            except Exception as e:
                if self.video_streaming:
                    self._notify_status(f"Video receiver error: {e}")
                break
        
        sock.close()
        cv2.destroyAllWindows()
    
    def cleanup(self):
        """Cleanup resources"""
        self.end_audio_call()
        self.end_video_call()
        
        if self.control_socket:
            self.control_socket.close()