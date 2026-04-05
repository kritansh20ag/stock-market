from pydantic import BaseModel


class AnalyzeRequest(BaseModel):
    symbol: str


class AnalyzeResponse(BaseModel):
    task_id: str


class StockInfo(BaseModel):
    symbol: str
    name: str
    sector: str
    index: str
    market_cap_bucket: str
