# LAN Messenger - Vercel Deployment

This directory contains files to deploy the LAN Messenger web version to Vercel.

## Important Notes

The LAN Messenger is primarily designed to run as a desktop application on your local network. The web version deployed on Vercel serves as a showcase and download page, but lacks the full functionality of the local version, as peer-to-peer networking is not possible in a web environment.

## Deployment Steps

1. Sign up for a Vercel account at [vercel.com](https://vercel.com) if you don't have one
2. Install the Vercel CLI:
   ```
   npm install -g vercel
   ```
3. Log in to Vercel from the command line:
   ```
   vercel login
   ```
4. Navigate to this directory and deploy:
   ```
   cd vercel_deployment
   vercel
   ```
5. Follow the prompts to deploy your project

## Deployment Structure

- `app.py` - A simplified Flask application for the web version
- `vercel.json` - Configuration for Vercel deployment
- `requirements.txt` - Python dependencies
- `templates/` - Web templates directory
  - `index.html` - The main landing page

## Custom Domain (Optional)

After deploying, you can set up a custom domain in the Vercel dashboard:
1. Go to your project in the Vercel dashboard
2. Click on "Settings"
3. Navigate to "Domains"
4. Add your custom domain

## GitHub Integration

For automatic deployments when code changes:
1. Push this repository to GitHub
2. Connect your GitHub repository to Vercel
3. Enable automatic deployments