from fastapi import FastAPI, HTTPException

from quoter import QuoteRequest, process_quote
from swdata import cache_data_if_needed

app = FastAPI()
cache_data_if_needed()


@app.get("/")
async def root():
    return {"message": "Please use POST /quote"}


@app.post("/quote")
async def quote(quote_request: QuoteRequest):
    try:
        return process_quote(quote_request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
