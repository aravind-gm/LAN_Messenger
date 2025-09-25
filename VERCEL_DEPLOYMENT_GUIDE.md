# Deploying LAN Messenger to Vercel

This guide explains how to deploy the web version of LAN Messenger to Vercel.

## Prerequisites

1. A [Vercel](https://vercel.com) account
2. [Node.js](https://nodejs.org) installed (required for Vercel CLI)
3. [Git](https://git-scm.com) installed

## Step 1: Set Up GitHub Repository

First, push your LAN Messenger code to GitHub:

```bash
# Initialize git repository (if not done already)
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit"

# Add remote repository
git remote add origin https://github.com/aravind-gm/LAN_Messenger.git

# Push to GitHub
git push -u origin master
```

## Step 2: Deploy with Vercel Dashboard (Option 1)

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click "New Project"
3. Import your GitHub repository
4. Configure the project:
   - Framework Preset: Other
   - Root Directory: `vercel_deployment`
   - Build Command: Leave as default
   - Output Directory: Leave as default
5. Click "Deploy"

## Step 3: Deploy with Vercel CLI (Option 2)

1. Install Vercel CLI:
   ```bash
   npm install -g vercel
   ```

2. Login to Vercel:
   ```bash
   vercel login
   ```

3. Navigate to the deployment directory:
   ```bash
   cd vercel_deployment
   ```

4. Deploy the project:
   ```bash
   vercel
   ```

5. Follow the CLI prompts to complete the deployment

## Step 4: Configure Custom Domain (Optional)

1. Go to your project settings in the Vercel dashboard
2. Click on "Domains"
3. Add your domain and follow the instructions for DNS configuration

## Understanding the Deployment

The web version has these limitations compared to the local version:

1. **No Peer-to-Peer Communication**: The web version cannot discover or communicate with peers on your local network
2. **No Audio/Video Calls**: WebRTC capabilities are not implemented in the web version
3. **No File Transfers**: Direct file sharing is not available

The web version serves primarily as a landing page and download portal for the full desktop application.

## Structure of the Deployed Version

- `app.py`: Simple Flask application serving the web interface
- `vercel.json`: Vercel configuration for Python deployment
- `requirements.txt`: Python dependencies
- `templates/index.html`: Web interface

## Troubleshooting

If you encounter issues:

1. Check the Vercel deployment logs in the dashboard
2. Ensure all required files are in the correct directories
3. Verify that `requirements.txt` contains all necessary dependencies
4. Try a manual deployment via Vercel CLI for more detailed error messages