# TikTokFlow AI Vercel Demo

This folder is the public deployable version of the Agent demo.

## Environment Variables

Set these in Vercel Project Settings -> Environment Variables:

```text
APP_KEY=<official compute app key>
MODEL_ID=GLM-5.1
AI_BASE_URL=https://ai.synnovator.com/v1
```

Do not put `APP_KEY` in `public/index.html`.

## Deploy

Install Vercel CLI and deploy this folder:

```powershell
cd deploy\vercel
npm install -g vercel
vercel --prod
```

After deployment, Vercel will print a public URL, for example:

```text
https://tiktokflow-ai-agent-demo.vercel.app
```

Use that URL as the demo link.

