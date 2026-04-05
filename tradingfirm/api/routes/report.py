"""PDF report generation and download route."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from tradingfirm.api.routes.analyze import _tasks
from tradingfirm.api.pdf.generator import generate_analysis_pdf

router = APIRouter(prefix="/api/report", tags=["report"])


@router.get("/{symbol}/pdf")
async def download_pdf(symbol: str):
    """Generate and download a PDF analysis report for the most recent analysis."""
    # Find the most recent completed analysis for this symbol
    task_data = None
    for task in _tasks.values():
        if (
            task.get("symbol") == symbol
            and task.get("status") == "complete"
        ):
            task_data = task
            break

    if not task_data:
        raise HTTPException(
            status_code=404,
            detail=f"No completed analysis found for {symbol}. Run an analysis first.",
        )

    pdf_bytes = generate_analysis_pdf(task_data)

    clean_symbol = symbol.replace(".NS", "").replace(".BO", "")
    filename = f"TradingCompanion_{clean_symbol}_Report.pdf"

    return StreamingResponse(
        iter([pdf_bytes]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
