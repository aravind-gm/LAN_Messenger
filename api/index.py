"""
Vercel API endpoint for LAN Messenger Web Edition
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from web_full import app

# Create handler for serverless function
def handler(request, response):
    return app(request, response)