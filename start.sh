#!/bin/bash
# Starts backend (8000) and frontend dev server (5173)
(cd backend && python3 -m uvicorn app.main:app --port 8000) &
(cd frontend && npm run dev)
