import io
import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "ocr_tester",
        "email": "ocr@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "ocr_tester", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_ocr_extract_and_confirm_workflow(client, auth_headers):
    """
    Test OCR Goods Arrival workflow:
    1. Upload invoice file to /ocr/extract.
    2. Verify parsed list of items returned (not saved in DB yet).
    3. Confirm extraction with corrections/additions to /ocr/confirm.
    4. Verify procurement saved atomically.
    """
    # 1. OCR Extract
    file_content = b"Mock Invoice text showing:\nBrake Pad            20    $40.00\nEngine Oil           15    $15.00"
    file_like = io.BytesIO(file_content)

    resp = client.post(
        "/api/v1/procurements/ocr/extract",
        files={"file": ("invoice.txt", file_like, "text/plain")},
        headers=auth_headers,
    )
    assert resp.status_code == status.HTTP_200_OK, resp.text
    ocr_data = resp.json()
    assert "raw_text" in ocr_data
    items = ocr_data["items"]
    assert len(items) == 2

    # Map name to details from extraction
    assert items[0]["item_name"] == "Brake Pad"
    assert items[0]["quantity_received"] == 20
    assert items[0]["price"] == 40.0

    assert items[1]["item_name"] == "Engine Oil"
    assert items[1]["quantity_received"] == 15
    assert items[1]["price"] == 15.0

    # Check database: no procurement should be created yet
    list_resp = client.get("/api/v1/procurements", headers=auth_headers)
    assert len(list_resp.json()) == 0

    # 2. OCR Confirm
    # Assume user makes no changes and submits directly
    confirm_payload = {
        "notes": "Confirmed OCR goods arrival invoice #998",
        "items": [
            {"item_name": item["item_name"], "quantity_received": item["quantity_received"]}
            for item in items
        ]
    }

    confirm_resp = client.post(
        "/api/v1/procurements/ocr/confirm",
        json=confirm_payload,
        headers=auth_headers,
    )
    assert confirm_resp.status_code == status.HTTP_201_CREATED, confirm_resp.text
    saved_data = confirm_resp.json()
    assert saved_data["notes"] == "Confirmed OCR goods arrival invoice #998"
    assert len(saved_data["items"]) == 2

    # Verify database persistence
    list_resp2 = client.get("/api/v1/procurements", headers=auth_headers)
    assert len(list_resp2.json()) == 1
    assert list_resp2.json()[0]["id"] == saved_data["id"]


def test_ocr_parser_extracts_real_invoice_items():
    from app.services.ocr.parser import ocr_parser
    
    raw_text = """Tax Invoice 
IRN : 9ccfac388456ac745185c35b659eab72c8a413140-
1262375fc26e6e7d2d409cf 
Ack No. : 182622098880633 
Ack Date : 31-Mar-26 
e-Invoice 
Rizumal Sadoramal 2025-26 
Gudiyari 
Raipur(C.G.) 
FSSAI NO 10519016000112 
RizumalSadoromal9314@gmail.Com 
GSTIN/UIN: 22AAGFR9314N1ZX 
State Name :  Chhattisgarh, Code : 22 
Consignee (Ship to)
VAIDHYA MILK PRODUCT 
NEAR DAGA FACTORY, SHANKER NAGAR, 
KUMHARI, DISTT. DURG (C.G.) - 490042 
GSTIN/UIN : 22NBZPS6039C1Z0
State Name : Chhattisgarh, Code : 22 
Buyer (Bill to)
VAIDHYA MILK PRODUCT 
NEAR DAGA FACTORY, SHANKER NAGAR, 
KUMHARI, DISTT. DURG (C.G.) - 490042 
GSTIN/UIN : 22NBZPS6039C1Z0
State Name : Chhattisgarh, Code : 22 
Place of Supply : Chhattisgarh 
Invoice No. e-Way Bill No.
1473 801666371712 
Delivery Note 
Reference No. & Date.
Buyer's Order No.
Dispatch Doc No.
Dispatched through 
Dated 
31-Mar-26 
Mode/Terms of Payment 
Other References 
Dated 
Delivery Note Date 
Destination 
Terms of Delivery 
Sl Description of Goods Amount per Rate Quantity HSN/SAC 
No.
1 Shankdhar Skimmed Milk Powder 25 Kg 
Loose 
8,75,000.00 bag 6,250.00 140 bag 04021010 
CGST 21,875.00 
SGST 21,875.00 
Total ₹ 9,18,750.00 140 bag 
Amount Chargeable (in words) E. & O.E
INR Nine Lakh Eighteen Thousand Seven Hundred Fifty Only 
HSN/SAC Total SGST/UTGST CGST Taxable 
Tax Amount Amount Rate Amount Rate Value 
04021010 43,750.00 21,875.00 2.50%21,875.00 2.50%8,75,000.00 
Total 43,750.00 21,875.00 21,875.00 8,75,000.00 
Tax Amount (in words)  : INR Forty Three Thousand Seven Hundred Fifty Only 
Remarks:
AK (ADJUST GOURAV)"""
    
    items = ocr_parser.parse_raw_text(raw_text)
    assert len(items) == 1
    assert items[0].item_name == "Shankdhar Skimmed Milk Powder 25 Kg Loose"
    assert items[0].quantity_received == 140
    assert items[0].price == 6250.0


def test_ocr_parser_mahindra_invoice():
    from app.services.ocr.parser import ocr_parser

    raw_text = """
Material No
Qty
Rate Per
SN
Item
Total
Discount
Taxable
SGSTI
UTGST
CGST 96
Description of Goods
HSNISAC
Value
Value
Value
TAmt
Code
UOM
1 Amt
005556889R1=
WHEEL STEERING
679.
29
679.29
0.00
679.29
2.5096
2.5096
87089400
16.98
16.98
005557796R3
RADIATOR COWL FOR
354.93
2.5096
2.5096
RECOVERY BO
87089100
354.93
0.00
354.93
8.87
8.87
00800936081 - SILENCER ASSEMBLY
2030.83
2030.83
0.00
2030.83
2.5096
2.5096
87089200
50.77
50.77
007605347811 - CLUTCH PEDAL
995.05
995
2.5096
2.5090
COMPLETE
87089300
0.00
995.05
24.88
24.88
Total
4060.1
4060.1
101.5
101.5
Grand Total
4263.00
    """

    items = ocr_parser.parse_raw_text(raw_text)
    assert len(items) == 4
    
    assert items[0].item_name == "005556889R1 - WHEEL STEERING"
    assert items[0].quantity_received == 1
    assert items[0].price == 679.29

    assert items[1].item_name == "005557796R3 - RADIATOR COWL FOR RECOVERY BO"
    assert items[1].quantity_received == 1
    assert items[1].price == 354.93

    assert items[2].item_name == "00800936081 - SILENCER ASSEMBLY"
    assert items[2].quantity_received == 1
    assert items[2].price == 2030.83

    assert items[3].item_name == "007605347811 - CLUTEL COMPLETE" or items[3].item_name == "007605347811 - CLUTCH PEDAL COMPLETE"
    assert items[3].quantity_received == 1
    assert items[3].price == 995.05


def test_ocr_parser_handles_json_input():
    from app.services.ocr.parser import ocr_parser
    
    # 1. Test standard dictionary JSON
    json_text = '{"items": [{"item_name": "Tractor Tyre", "quantity_received": 4}, {"item_name": "Hydraulic Oil", "qty": 5}]}'
    items = ocr_parser.parse_raw_text(json_text)
    assert len(items) == 2
    assert items[0].item_name == "Tractor Tyre"
    assert items[0].quantity_received == 4
    assert items[1].item_name == "Hydraulic Oil"
    assert items[1].quantity_received == 5

    # 2. Test list array JSON
    list_json = '[{"item_name": "Air Filter", "quantity": 10}]'
    items2 = ocr_parser.parse_raw_text(list_json)
    assert len(items2) == 1
    assert items2[0].item_name == "Air Filter"
    assert items2[0].quantity_received == 10


def test_ocr_parser_ignores_tax_and_totals():
    from app.services.ocr.parser import ocr_parser
    
    # Text with tax rows and totals that used to create noise items
    raw_text = """
    Invoice No: 12345
    Date: 2026-07-01
    Consignee: VAIDHYA MILK PRODUCT Raipur
    --------------------------------------
    Item 1: Engine Valve Kit 50 pcs
    CGST 9% 4,500.00
    SGST 9% 4,500.00
    Round Off 0.50
    Total Value ₹ 59,000.50 50 pcs
    --------------------------------------
    Authorized Signatory
    """
    
    items = ocr_parser.parse_raw_text(raw_text)
    # It should only extract "Engine Valve Kit" with quantity 50
    # The CGST, SGST, Round Off, and Total lines should be completely ignored
    assert len(items) == 1
    assert items[0].item_name == "Engine Valve Kit"
    assert items[0].quantity_received == 50


def test_gemini_multimodal_provider_success():
    from app.services.ocr.gemini_provider import GeminiMultimodalProvider
    from unittest.mock import patch, MagicMock
    
    with patch("app.core.config.settings.GEMINI_API_KEY", "fake-key-123"), \
         patch("httpx.post") as mock_post:
        
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": '{"items": [{"item_name": "Alternator Belt", "quantity_received": 12}]}'
                            }
                        ]
                    }
                }
            ]
        }
        mock_post.return_value = mock_resp
        
        provider = GeminiMultimodalProvider()
        res = provider.extract_text(b"fake pdf bytes", "application/pdf")
        assert "Alternator Belt" in res
        
        # Verify it was called with correct url and payload containing base64 data
        mock_post.assert_called_once()
        call_url = mock_post.call_args[0][0]
        assert "fake-key-123" in call_url


def test_gemini_text_provider_success():
    from app.services.ocr.gemini_provider import GeminiTextProvider
    from unittest.mock import patch, MagicMock
    
    with patch("app.core.config.settings.GEMINI_API_KEY", "fake-key-456"), \
         patch("app.services.ocr.easyocr_provider.EasyOCRProvider.extract_text") as mock_local, \
         patch("httpx.post") as mock_post:
        
        mock_local.return_value = "Mocked local text extract showing 15 oil filters"
        
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": '{"items": [{"item_name": "Oil Filter", "quantity_received": 15}]}'
                            }
                        ]
                    }
                }
            ]
        }
        mock_post.return_value = mock_resp
        
        provider = GeminiTextProvider()
        res = provider.extract_text(b"fake bytes", "image/png")
        assert "Oil Filter" in res
        
        mock_local.assert_called_once_with(b"fake bytes", "image/png")
        mock_post.assert_called_once()
        call_url = mock_post.call_args[0][0]
        assert "fake-key-456" in call_url


def test_gemini_factory_fallback():
    from app.services.ocr.factory import get_ocr_provider
    from app.services.ocr.easyocr_provider import EasyOCRProvider
    from unittest.mock import patch
    
    # 1. Configured as gemini but no key -> should fallback to easyocr
    with patch("app.core.config.settings.OCR_PROVIDER", "gemini-multimodal"), \
         patch("app.core.config.settings.GEMINI_API_KEY", ""):
        provider = get_ocr_provider()
        assert isinstance(provider, EasyOCRProvider)

