# LAN Messenger - Vercel Deployment Summary

## Overview

This document provides a summary of the LAN Messenger Vercel deployment setup and explains how to deploy the application to Vercel.

## What is Deployed to Vercel?

The Vercel deployment is a simplified web version of the LAN Messenger application that serves as:

1. A landing page for the project
2. A showcase of available features
3. A download portal for the full desktop application

**Important Note:** The web version lacks the peer-to-peer functionality of the desktop version because:
- Web browsers cannot discover other peers on a local network
- Direct TCP/UDP connections between browsers are limited
- WebRTC would require significant rearchitecting of the application

## Deployment Files

The following files are included in the Vercel deployment:

- `vercel_deployment/app.py` - A simplified Flask application
- `vercel_deployment/vercel.json` - Vercel configuration
- `vercel_deployment/requirements.txt` - Dependencies for Vercel
- `vercel_deployment/templates/index.html` - Landing page
- `.github/workflows/vercel-deploy.yml` - GitHub Actions for automated deployment

## Deployment Steps

### Option 1: Manual Deployment

1. Sign up for a Vercel account at [vercel.com](https://vercel.com)
2. Install the Vercel CLI:
   ```
   npm install -g vercel
   ```
3. Login to Vercel:
   ```
   vercel login
   ```
4. Deploy from the vercel_deployment directory:
   ```
   cd vercel_deployment
   vercel
   ```

### Option 2: GitHub Integration (Recommended)

1. Push your repository to GitHub
2. Go to [Vercel Dashboard](https://vercel.com/dashboard)
3. Click "New Project" > Import from GitHub
4. Select your repository
5. Configure the project:
   - Framework: Other
   - Root Directory: `vercel_deployment`
6. Click "Deploy"

### Option 3: Automated GitHub Actions

1. Push your repository to GitHub
2. Set up GitHub secrets:
   - `VERCEL_TOKEN`: Your Vercel API token
   - `VERCEL_PROJECT_ID`: Your Vercel project ID
   - `VERCEL_ORG_ID`: Your Vercel organization ID
3. Push to main/master branch to trigger automatic deployment

## Environment Variables

No additional environment variables are required for the basic deployment.

## Custom Domain (Optional)

To set up a custom domain:
1. Go to your project settings in the Vercel dashboard
2. Click on "Domains"
3. Add your domain and follow the DNS configuration instructions

## After Deployment

Once deployed:
1. Update the README.md with your actual Vercel URL
2. Test the deployed site to ensure it works properly

## Limitations

The web version deployed to Vercel:
- Cannot communicate with other peers
- Cannot send/receive files
- Does not support audio/video calls
- Does not store message history

It serves primarily as an informational landing page for the project.

## Troubleshooting

If deployment fails:
1. Check Vercel logs for specific errors
2. Ensure all dependencies are included in requirements.txt
3. Verify the Flask application is correctly configured for Vercel
4. Try a manual deployment with `vercel --debug` for detailed logs