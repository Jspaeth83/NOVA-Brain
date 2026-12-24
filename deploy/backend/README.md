# NOVA Brain backend cloud deployment

The Vercel frontend is a static web application. It does not launch the FastAPI backend.

## Before public deployment

Do not expose the existing FastAPI application publicly without authentication and tenant isolation: its document, workspace, upload, and account endpoints were designed for a local environment. Configure persistent storage for documents and application data, backups, upload limits, and secret management. Ollama/local models and long-running OCR jobs require separate workers or infrastructure.

## Deployment sequence

1. Choose a Python hosting service with persistent storage and HTTPS.
2. Deploy from this repository with working directory at repository root. Install dependencies from `backend/requirements.txt` plus `python-multipart` (required by UploadFile routes). Start with `uvicorn backend.api.main:app --host 0.0.0.0 --port $PORT` (adapt variable syntax to host).
3. Add authentication, tenant-scoped authorization and protected storage before enabling external traffic or uploading real customer documents.
4. Configure CORS for the actual Vercel frontend origin. Do not use `*` with credentials.
5. Verify `/health` and authenticated business endpoints.
6. In Vercel project settings, set `VITE_API_URL` to the HTTPS base URL of the secured backend, then redeploy the frontend. The frontend currently falls back to `/api` when this variable is absent.

The `/health` response only confirms process availability; it does not validate database, storage, security or AI readiness.
