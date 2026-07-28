"""Uvicorn entry point: run with `python -m server` or `uvicorn server:app`."""

import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8001, reload=False)
