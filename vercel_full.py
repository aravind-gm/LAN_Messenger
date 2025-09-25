"""
Vercel deployment adapter for LAN Messenger Web Edition
This file is configured to work with Vercel's serverless functions
"""

import os
import sys
from web_full import app

# For Vercel deployment
if __name__ == "__main__":
    app.run()