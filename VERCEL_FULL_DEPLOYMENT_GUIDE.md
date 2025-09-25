# Deploying LAN Messenger Web Edition to Vercel

This guide walks you through deploying the full-featured LAN Messenger Web Edition to Vercel, making it accessible from anywhere on the internet.

## Prerequisites

1. A [Vercel](https://vercel.com) account (you can sign up with GitHub, GitLab, or email)
2. Git installed on your machine (optional, for GitHub deployment)
3. The LAN Messenger codebase with web_full.py

## Deployment Options

### Option 1: Direct Deployment from Vercel Dashboard

1. **Prepare your project**:
   - Make sure your project has the following files:
     - `web_full.py` - Main web application
     - `templates/full_index.html` - Web UI template
     - `vercel.json` - Vercel configuration
     - `requirements.txt` - Dependencies
     - `api/index.py` - Serverless function entry point

2. **Log in to Vercel**:
   - Go to [vercel.com](https://vercel.com) and log in

3. **Create a new project**:
   - Click "Add New" → "Project"
   - Import your project from GitHub or upload directly
   - Select the LAN Messenger repository

4. **Configure project**:
   - **Build Command**: Leave empty (Vercel will detect Python automatically)
   - **Output Directory**: Leave empty
   - **Install Command**: `pip install -r requirements.txt`
   - **Development Command**: `python web_full.py`

5. **Environment Variables** (if needed):
   - Add any environment variables your app needs

6. **Click "Deploy"**:
   - Wait for deployment to complete
   - Your app will be available at `https://your-project-name.vercel.app`

### Option 2: Using Vercel CLI

1. **Install Vercel CLI**:
   ```cmd
   npm install -g vercel
   ```

2. **Log in to Vercel CLI**:
   ```cmd
   vercel login
   ```

3. **Navigate to your project**:
   ```cmd
   cd C:\LAN_Messenger
   ```

4. **Deploy to Vercel**:
   ```cmd
   vercel
   ```

5. **Follow the prompts**:
   - Set up and deploy? `Y`
   - Link to existing project? `N`
   - What's your project name? `lan-messenger`
   - In which directory is your code? `./`
   - Want to override settings? `N`

6. **Access your deployed app**:
   - The CLI will provide a URL to your deployed application

## WebSocket Configuration on Vercel

Vercel's serverless functions have some limitations with WebSockets. Here's how our configuration addresses this:

1. **Socket.IO Configuration**:
   - We use Socket.IO's polling fallback for environments where WebSockets aren't fully supported
   - This is handled in the `socketio = SocketIO(app, cors_allowed_origins="*")` line in web_full.py

2. **Route Configuration**:
   - The `vercel.json` file includes special routing for Socket.IO paths
   - This ensures requests to `/socket.io/` are handled correctly

## Limitations of Vercel Deployment

1. **Connection Limits**:
   - Vercel's free tier has limits on concurrent connections
   - For high-traffic applications, consider upgrading to a paid plan

2. **Serverless Architecture**:
   - Functions may "cold start" after periods of inactivity
   - This can cause slight delays in initial response times

3. **Persistent Storage**:
   - Files and messages stored on Vercel are ephemeral
   - For production, connect to a persistent database like MongoDB Atlas or Firebase

## Scaling Your Deployment

For a production environment with many users:

1. **Add a Database**:
   - Replace file-based storage with MongoDB, Firebase, or SQL database
   - Update `message_storage.py` to use the database instead of JSON files

2. **Media Storage**:
   - Store files in Amazon S3, Google Cloud Storage, or similar
   - Update file handling code accordingly

3. **WebRTC Signaling**:
   - For better WebRTC performance, consider a dedicated STUN/TURN server
   - Update ICE server configuration in `full_index.html`

## Testing Your Deployment

1. **Basic Functionality**:
   - Open your Vercel URL in a browser
   - Register with a username
   - Send and receive messages

2. **File Transfer**:
   - Test uploading and downloading files
   - Verify file types are handled correctly

3. **WebRTC Calls**:
   - Test audio and video calls between two clients
   - Check microphone and camera permissions

4. **Load Testing**:
   - Open multiple browser sessions to simulate concurrent users
   - Monitor performance and connection stability

## Troubleshooting

1. **Deploy Errors**:
   - Check Vercel build logs for Python package installation errors
   - Verify all required files are included in your deployment

2. **Socket.IO Connection Issues**:
   - Check browser console for connection errors
   - Verify the Socket.IO version in `requirements.txt` matches the client version

3. **WebRTC Not Working**:
   - Ensure HTTPS is being used (required for WebRTC)
   - Check browser console for ICE connection errors
   - Verify STUN server configuration

4. **File Upload Failures**:
   - Check file size limits (default: 50MB)
   - Verify Vercel function execution time limits are not exceeded

## Security Considerations

1. **Authentication**:
   - Add proper user authentication for production use
   - Consider OAuth, JWT, or similar authentication methods

2. **Input Validation**:
   - Validate all user inputs to prevent injection attacks
   - Sanitize filenames and message content

3. **Rate Limiting**:
   - Implement rate limiting to prevent abuse
   - Consider using a middleware solution

4. **Environment Variables**:
   - Store sensitive configuration in Vercel environment variables
   - Never hardcode secrets in your code

---

For additional support or questions about your Vercel deployment, refer to the [Vercel documentation](https://vercel.com/docs) or create an issue on the project repository.