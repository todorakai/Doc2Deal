"""Deal management and export endpoints."""
from decimal import Decimal
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Depends, Query, Response
from supabase import Client
from services.deal_service import DealService
from services.covenant_service import CovenantService
from services.export_service import ExportService
from services.supabase_client import get_supabase_client
from models.deal import Deal, DealSummary
from models.covenant import CovenantStatus, SimulationRequest
from models.export import TermSheet, ExportUrls

router = APIRouter(prefix="/api/deals", tags=["deals"])


def get_deal_service(db: Client = Depends(get_supabase_client)) -> DealService:
    return DealService(db)


def get_covenant_service() -> CovenantService:
    return CovenantService()


def get_export_service() -> ExportService:
    return ExportService()


@router.get("", response_model=List[DealSummary])
async def list_deals(
    search: Optional[str] = Query(None, description="Search by borrower name or facility type"),
    deal_service: DealService = Depends(get_deal_service)
):
    """
    List all deals with optional search filter.
    
    Returns a summary view of deals for the list page.
    """
    return await deal_service.list_deals(search=search)


@router.get("/{deal_id}", response_model=Deal)
async def get_deal(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service)
):
    """
    Get a deal by ID with all related data.
    
    Includes covenants and reporting dates.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    return deal


@router.delete("/{deal_id}")
async def delete_deal(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service)
):
    """
    Delete a deal and all related data.
    """
    deleted = await deal_service.delete_deal(deal_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    return {"message": "Deal deleted successfully"}


@router.get("/{deal_id}/term-sheet", response_model=TermSheet)
async def get_term_sheet(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service),
    export_service: ExportService = Depends(get_export_service)
):
    """
    Get term sheet data for a deal.
    
    Returns formatted data for the term sheet view.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    return export_service.generate_term_sheet(deal)


@router.post("/{deal_id}/simulate", response_model=List[CovenantStatus])
async def simulate_covenants(
    deal_id: str,
    request: SimulationRequest,
    deal_service: DealService = Depends(get_deal_service),
    covenant_service: CovenantService = Depends(get_covenant_service)
):
    """
    Simulate covenant breaches with provided metric values.
    
    Returns status for each covenant including breach detection
    and remediation suggestions.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    return covenant_service.simulate_all_covenants(deal.covenants, request.metrics)


@router.get("/{deal_id}/covenants/status", response_model=List[CovenantStatus])
async def get_covenant_status(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service),
    covenant_service: CovenantService = Depends(get_covenant_service)
):
    """
    Get current status of all covenants for a deal.
    
    Returns status without simulation (just days until test, etc.)
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    return [
        covenant_service.get_covenant_status(cov)
        for cov in deal.covenants
    ]


@router.get("/{deal_id}/export/csv")
async def export_csv(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service),
    export_service: ExportService = Depends(get_export_service)
):
    """
    Export deal data as CSV.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    csv_content = export_service.generate_csv(deal)
    
    borrower_slug = deal.borrower_name.lower().replace(" ", "_")[:30]
    filename = f"trade_pack_{borrower_slug}.csv"
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/{deal_id}/export/pdf")
async def export_pdf(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service),
    export_service: ExportService = Depends(get_export_service)
):
    """
    Export deal data as PDF term sheet.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    pdf_content = export_service.generate_pdf(deal)
    
    borrower_slug = deal.borrower_name.lower().replace(" ", "_")[:30]
    filename = f"term_sheet_{borrower_slug}.pdf"
    
    return Response(
        content=pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/{deal_id}/export", response_model=ExportUrls)
async def get_export_urls(
    deal_id: str,
    deal_service: DealService = Depends(get_deal_service)
):
    """
    Get export URLs for CSV and PDF downloads.
    """
    deal = await deal_service.get_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail=f"Deal with ID {deal_id} not found")
    
    # Return relative URLs to the export endpoints
    return ExportUrls(
        csv_url=f"/api/deals/{deal_id}/export/csv",
        pdf_url=f"/api/deals/{deal_id}/export/pdf"
    )
