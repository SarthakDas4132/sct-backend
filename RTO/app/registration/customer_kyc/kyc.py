from sqlalchemy.orm import Session
from app.models.case import CustomerDetails
from app.models.document import CustomerDocument, VehicleDocument
from app.core.exceptions import ValidationError

def create_kyc_parties_and_docs(db: Session, case_id: str, case_type: str, party_data: dict) -> None:
    if case_type.upper() == "NEW":
        customer_name = party_data.get("customer_name")
        customer_mobile = party_data.get("customer_mobile")
        
        if not customer_name or not customer_mobile:
            raise ValidationError("customer_name and customer_mobile are required for NEW cases.")
            
        cust = CustomerDetails(
            case_id=case_id,
            party_type="CUSTOMER",
            name=customer_name,
            mobile=customer_mobile,
            email=party_data.get("customer_email")
        )
        db.add(cust)
        
        # New Tractor required customer docs: Aadhaar, PAN, Address Proof, Photo, Signature
        required_types = ["Aadhaar", "PAN", "Address Proof", "Photo", "Signature"]
        for dtype in required_types:
            doc = CustomerDocument(
                case_id=case_id,
                party_type="CUSTOMER",
                document_type=dtype,
                status="Pending"
            )
            db.add(doc)
            
        # Vehicle docs: Invoice, RC, Insurance (required for NEW)
        for dtype in ["Invoice", "RC", "Insurance"]:
            vdoc = VehicleDocument(
                case_id=case_id,
                document_type=dtype,
                status="Pending"
            )
            db.add(vdoc)
        
    elif case_type.upper() == "TRANSFER":
        buyer_name = party_data.get("buyer_name")
        buyer_mobile = party_data.get("buyer_mobile")
        seller_name = party_data.get("seller_name")
        seller_mobile = party_data.get("seller_mobile")
        
        if not buyer_name or not buyer_mobile or not seller_name or not seller_mobile:
            raise ValidationError("buyer_name, buyer_mobile, seller_name, and seller_mobile are required for TRANSFER cases.")
            
        buyer = CustomerDetails(
            case_id=case_id,
            party_type="BUYER",
            name=buyer_name,
            mobile=buyer_mobile,
            email=party_data.get("buyer_email")
        )
        seller = CustomerDetails(
            case_id=case_id,
            party_type="SELLER",
            name=seller_name,
            mobile=seller_mobile,
            email=party_data.get("seller_email")
        )
        db.add(buyer)
        db.add(seller)
        
        # Old/Exchange required docs for buyer: Aadhaar, PAN, Address Proof
        for dtype in ["Aadhaar", "PAN", "Address Proof"]:
            doc = CustomerDocument(
                case_id=case_id,
                party_type="BUYER",
                document_type=dtype,
                status="Pending"
            )
            db.add(doc)
            
        # Old/Exchange required docs for seller: Aadhaar, PAN, Address Proof
        for dtype in ["Aadhaar", "PAN", "Address Proof"]:
            doc = CustomerDocument(
                case_id=case_id,
                party_type="SELLER",
                document_type=dtype,
                status="Pending"
            )
            db.add(doc)
            
        # Vehicle docs: Existing RC, Existing Insurance, RC, Insurance
        for dtype in ["Existing RC", "Existing Insurance", "RC", "Insurance"]:
            vdoc = VehicleDocument(
                case_id=case_id,
                document_type=dtype,
                status="Pending"
            )
            db.add(vdoc)
    else:
        raise ValidationError(f"Invalid case type: {case_type}")
        
    db.commit()
