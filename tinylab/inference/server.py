"""FastAPI server for the trained model inference API."""

import uvicorn

from .api import app


if __name__ == "__main__":
    uvicorn.run("tinylab.inference.api:app", host="0.0.0.0", port=8000)
