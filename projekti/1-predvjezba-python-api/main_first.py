"""Minimalni FastAPI primjer: Swagger i jedan GET health endpoint."""

from fastapi import FastAPI

app = FastAPI(title="Prvi Python API")


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main_first:app", host="127.0.0.1", port=8090, reload=True)
