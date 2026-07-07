from typing import List, Optional
from fastapi import APIRouter, Depends, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.procurement import ProcurementInput, ProcurementResponse, ProcurementConfirmInput, ProcurementItemInput
from app.schemas.ocr import OCRExtractResponse
from app.services.procurement_service import procurement_service
from app.services.ocr.ocr_service import ocr_service
from app.models.user import User

router = APIRouter()

# In-memory cache for storing last extracted OCR items per user
last_extracted_ocr = {}


@router.post(
    "/manual",
    response_model=ProcurementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Record Procurement via Manual Entry",
)
def create_manual_procurement(
    procurement_in: ProcurementInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Creates a validated Procurement and its items from manual entry.
    Arriving items are matched against ItemMaster by name. If they don't exist,
    they are created immediately without admin approval.
    """
    return procurement_service.create_procurement(db, data=procurement_in, current_user=current_user)


@router.post(
    "/ocr/extract",
    response_model=OCRExtractResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract Structured Data from Invoice PDF/Image",
)
async def extract_ocr_data(
    file: UploadFile = File(..., description="Invoice PDF or Image file"),
    current_user: User = Depends(get_current_user),
):
    """
    Upload an invoice image or PDF.
    Runs the OCR pipeline to parse names and quantities.
    Returns structured JSON for user review and editing.
    Also caches results in memory for the /ocr/confirm endpoint.
    """
    file_bytes = await file.read()
    result = ocr_service.extract(file_bytes, file.content_type)
    # Cache the extracted items list for the current user
    last_extracted_ocr[current_user.id] = result.items
    return result


@router.post(
    "/ocr/confirm",
    response_model=ProcurementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Confirm and Save OCR-extracted Procurement",
)
def confirm_ocr_procurement(
    procurement_in: ProcurementConfirmInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Saves the edited preview of the OCR output.
    If the payload does not contain an items list, it automatically
    resolves and saves the items from the last OCR extraction.
    """
    items = procurement_in.items
    if not items:
        cached = last_extracted_ocr.get(current_user.id)
        if not cached:
            from app.core.exceptions import ProcurementValidationException
            raise ProcurementValidationException(
                "No previously extracted OCR items found. Please run /ocr/extract first or provide items."
            )
        items = [
            ProcurementItemInput(
                item_name=item.item_name,
                quantity_received=item.quantity_received
            )
            for item in cached
        ]

    data = ProcurementInput(notes=procurement_in.notes, items=items)
    return procurement_service.create_procurement(db, data=data, current_user=current_user)


@router.post(
    "/ocr/extract-and-save",
    response_model=ProcurementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Extract and Save OCR Procurement in One Step",
)
async def extract_and_save_ocr(
    file: UploadFile = File(..., description="Invoice PDF or Image file"),
    notes: Optional[str] = Form(None, description="Optional notes for this procurement"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Uploads the invoice file, runs local OCR, and immediately saves the 
    procurement and matching ItemMaster entries in a single step.
    """
    file_bytes = await file.read()
    ocr_result = ocr_service.extract(file_bytes, file.content_type)
    
    items_in = [
        ProcurementItemInput(
            item_name=item.item_name,
            quantity_received=item.quantity_received
        )
        for item in ocr_result.items
    ]
    
    data = ProcurementInput(
        notes=notes or f"Auto-extracted and saved from {file.filename}",
        items=items_in
    )
    return procurement_service.create_procurement(db, data=data, current_user=current_user)


@router.get(
    "",
    response_model=List[ProcurementResponse],
    summary="List All Procurements",
)
def list_all_procurements(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List recent procurements ordered by creation date."""
    return procurement_service.get_all_procurements(db, skip=skip, limit=limit)


@router.get(
    "/{procurement_id}",
    response_model=ProcurementResponse,
    summary="Get Procurement by ID",
)
def read_procurement(
    procurement_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve full details of a specific procurement with its items."""
    return procurement_service.get_procurement(db, procurement_id=procurement_id)
