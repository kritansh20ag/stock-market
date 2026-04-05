"""Trading Companion API — FastAPI backend serving the Next.js frontend.

Run with: uvicorn tradingfirm.api.main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from tradingfirm.api.routes.stocks import router as stocks_router
from tradingfirm.api.routes.analyze import router as analyze_router
from tradingfirm.api.routes.report import router as report_router

app = FastAPI(
    title="Trading Companion API",
    description="AI-powered multi-agent stock analysis for Indian equities",
    version="1.0.0",
)

# CORS for Next.js dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(stocks_router)
app.include_router(analyze_router)
app.include_router(report_router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "product": "Trading Companion", "version": "1.0.0"}
