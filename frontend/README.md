# LinkBrand AI Frontend

## Run Locally

1. Copy `.env.local.example` to `.env.local`
2. Install dependencies:
   `npm install`
3. Start the app:
   `npm run dev`

Frontend runs on `http://localhost:3000`.

## Production Build

```powershell
npm run build
npm run start
```

## Docker

A production Dockerfile is included. It builds the Next.js app and serves it with `next start` on port `3000`.
