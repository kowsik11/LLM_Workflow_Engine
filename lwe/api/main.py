from __future__ import annotations

from fastapi import FastAPI

from lwe import __version__

app = FastAPI(title="LWE++ API", version=__version__)


@app.get("/health")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


def run() -> None:
    import uvicorn

    uvicorn.run("lwe.api.main:app", host="0.0.0.0", port=8000, reload=True)
