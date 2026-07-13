# API Integration & JSON Reference Guide - TractorOS RTO Module

This document is a comprehensive integration guide for the **Registration & Compliance (RTO + Insurance) Module** of TractorOS. It lists the exact URL routes, HTTP methods, headers, query parameters, request payloads, and response bodies for every step of the case lifecycle.

---

## 1. Environment Configuration

* **Base URL:** `http://127.0.0.1:8002/api/v1`
* **Content-Type Header:** `application/json` (except for uploads, which use `multipart/form-data`)
* **Authorization Header:** `Bearer {JWT_ACCESS_TOKEN}`

---

## 2. Authentication Flow

### A. Login & Token Retrieval
* **HTTP Method:** `POST`
* **Route:** `/auth/login`
* **Content-Type:** `application/x-www-form-urlencoded`

#### **Request Body Parameters:**
| Key | Value (Example) |
| :--- | :--- |
| `username` | `junnar_exec` (or `rto_manager`, `super_admin`) |
| `password` | `password123` |

#### **Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### B. Fetch Logged-in Profile
* **HTTP Method:** `GET`
* **Route:** `/auth/me`

#### **Success Response (200 OK):**
```json
{
  "id": 1,
  "username": "junnar_exec",
  "email": "junnar@tractoros.com",
  "full_name": "Junnar Executive",
  "role": "Branch RTO Executive",
  "branch": "Junnar",
  "is_active": true
}
```

---

## 3. Case Creation Flow (`POST /cases/`)

### A. New Tractor Case (`case_type: "NEW"`)
Used when booking a new tractor. Only a single customer party (`CUSTOMER`) is created, and `registration_number` is initialised as `null`.

#### **Request Body (JSON):**
```json
{
  "case_type": "NEW",
  "branch": "Junnar",
  "customer_name": "Rajesh Kumar",
  "customer_mobile": "9876543210",
  "customer_email": "rajesh@gmail.com",
  "registration_number": null,
  "model": "Mahindra Arjun Ultra 605",
  "invoice_number": "INV-2026-001"
}
```

#### **Success Response (201 Created):**
```json
{
  "id": "CASE-260710093657-4490",
  "branch": "Junnar",
  "case_type": "NEW",
  "status": "Pending Documents",
  "created_at": "2026-07-10T15:36:57Z",
  "updated_at": "2026-07-10T15:36:57Z",
  "customer_parties": [
    {
      "id": 1,
      "party_type": "CUSTOMER",
      "name": "Rajesh Kumar",
      "mobile": "9876543210",
      "email": "rajesh@gmail.com"
    }
  ],
  "tractor_details": {
    "id": 1,
    "registration_number": null,
    "model": "Mahindra Arjun Ultra 605",
    "invoice_number": "INV-2026-001"
  },
  "document_checklist": [
    { "document_type": "Aadhaar", "category": "CUSTOMER", "party_type": "CUSTOMER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "PAN", "category": "CUSTOMER", "party_type": "CUSTOMER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Address Proof", "category": "CUSTOMER", "party_type": "CUSTOMER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Photo", "category": "CUSTOMER", "party_type": "CUSTOMER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Signature", "category": "CUSTOMER", "party_type": "CUSTOMER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Invoice", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "RC", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Insurance", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null }
  ],
  "registration_details": null,
  "insurance_details": null,
  "timeline_events": [
    {
      "id": 1,
      "event_name": "Booking Created",
      "description": "Registration Case 'CASE-260710093657-4490' created for NEW tractor registration.",
      "created_by_user": "junnar_exec",
      "created_at": "2026-07-10T15:36:57Z"
    }
  ],
  "remarks": []
}
```

### B. Ownership Transfer Case (`case_type: "TRANSFER"`)
Used for second-hand/exchange tractors. Creates two customer parties (`BUYER` and `SELLER`). Requires the old tractor's `registration_number`.

#### **Request Body (JSON):**
```json
{
  "case_type": "TRANSFER",
  "branch": "Ambegaon",
  "buyer_name": "Amit Shah",
  "buyer_mobile": "9999988888",
  "buyer_email": "amit@buyer.com",
  "seller_name": "Vijay Mallya",
  "seller_mobile": "7777766666",
  "seller_email": "vijay@seller.com",
  "registration_number": "MH-12-RS-5678",
  "model": "Sonalika DI 35",
  "invoice_number": null
}
```

#### **Success Response (201 Created):**
```json
{
  "id": "CASE-260710153830-810F",
  "branch": "Ambegaon",
  "case_type": "TRANSFER",
  "status": "Pending Documents",
  "created_at": "2026-07-10T15:38:30Z",
  "updated_at": "2026-07-10T15:38:30Z",
  "customer_parties": [
    { "id": 2, "party_type": "BUYER", "name": "Amit Shah", "mobile": "9999988888", "email": "amit@buyer.com" },
    { "id": 3, "party_type": "SELLER", "name": "Vijay Mallya", "mobile": "7777766666", "email": "vijay@seller.com" }
  ],
  "tractor_details": {
    "id": 2,
    "registration_number": "MH-12-RS-5678",
    "model": "Sonalika DI 35",
    "invoice_number": null
  },
  "document_checklist": [
    { "document_type": "Aadhaar", "category": "CUSTOMER", "party_type": "BUYER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "PAN", "category": "CUSTOMER", "party_type": "BUYER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Address Proof", "category": "CUSTOMER", "party_type": "BUYER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Aadhaar", "category": "CUSTOMER", "party_type": "SELLER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "PAN", "category": "CUSTOMER", "party_type": "SELLER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Address Proof", "category": "CUSTOMER", "party_type": "SELLER", "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Existing RC", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Existing Insurance", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "RC", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null },
    { "document_type": "Insurance", "category": "VEHICLE", "party_type": null, "status": "Pending", "file_path": null, "remarks": null }
  ],
  "registration_details": null,
  "insurance_details": null,
  "timeline_events": [
    {
      "id": 2,
      "event_name": "Booking Created",
      "description": "Registration Case 'CASE-260710153830-810F' created for TRANSFER tractor registration.",
      "created_by_user": "ambegaon_exec",
      "created_at": "2026-07-10T15:38:30Z"
    }
  ],
  "remarks": []
}
```

---

## 4. Document Management Flow

### A. Document Upload
* **HTTP Method:** `POST`
* **Route:** `/documents/{case_id}/upload`
* **Content-Type:** `multipart/form-data`

#### **Request Body Parameters (Form-data):**
| Key | Type | Value (Example) | Description |
| :--- | :--- | :--- | :--- |
| `category` | Text | `CUSTOMER` | Document category (`CUSTOMER` or `VEHICLE`) |
| `document_type` | Text | `Aadhaar` | Document checklist type (e.g. PAN, Existing RC, Photo) |
| `party_type` | Text | `CUSTOMER` | Associated party (`CUSTOMER`, `BUYER`, `SELLER`). Leave blank for vehicle docs. |
| `provider` | Text | `manual` | Storage engine adapter name: `manual` or `digilocker` |
| `file` | File | `[file_binary]` | The document file attachment (PDF/JPG/PNG) |

#### **Success Response (200 OK):**
```json
{
  "case_id": "CASE-260710093657-4490",
  "document_category": "CUSTOMER",
  "document_type": "Aadhaar",
  "status": "Uploaded",
  "file_path": "uploads/cases/CASE-260710093657-4490/customer/aadhaar_rajesh_aadhaar.pdf"
}
```

### B. Approve Verification
Sets a document status to `Verified` (no remarks required).
* **HTTP Method:** `POST`
* **Route:** `/documents/{case_id}/verify`

#### **Request Body (JSON):**
```json
{
  "document_category": "CUSTOMER",
  "document_type": "Aadhaar",
  "party_type": "CUSTOMER",
  "status": "Verified",
  "remarks": null
}
```

#### **Success Response (200 OK):**
```json
{
  "id": 1,
  "case_id": "CASE-260710093657-4490",
  "document_type": "Aadhaar",
  "status": "Verified",
  "remarks": null,
  "verified_by_user": "junnar_exec",
  "verified_at": "2026-07-10T15:40:11Z"
}
```

### C. Reject Verification
Rejects a document. Requires a string in the `remarks` parameter.
* **HTTP Method:** `POST`
* **Route:** `/documents/{case_id}/verify`

#### **Request Body (JSON):**
```json
{
  "document_category": "CUSTOMER",
  "document_type": "Aadhaar",
  "party_type": "CUSTOMER",
  "status": "Rejected",
  "remarks": "Aadhaar photo is blurred and the signature is cut-off."
}
```

#### **Success Response (200 OK):**
```json
{
  "id": 2,
  "case_id": "CASE-260710093657-4490",
  "document_type": "Aadhaar",
  "status": "Rejected",
  "remarks": "Aadhaar photo is blurred and the signature is cut-off.",
  "verified_by_user": "junnar_exec",
  "verified_at": "2026-07-10T15:41:05Z"
}
```

---

## 6. Cases Queries & Remarks

### A. Fetch Case Details
* **HTTP Method:** `GET`
* **Route:** `/cases/{case_id}`

*(Returns the full populated RegistrationCase details object - see example in Section 3).*

### B. Add Case Manual Remark
* **HTTP Method:** `POST`
* **Route:** `/cases/{case_id}/remarks`

#### **Request Body (JSON):**
```json
{
  "content": "Verified customer identity manually because signature did not match initial booking form."
}
```

#### **Success Response (200 OK):**
```json
{
  "id": 1,
  "case_id": "CASE-260710093657-4490",
  "content": "Verified customer identity manually because signature did not match initial booking form.",
  "created_by_user": "junnar_exec",
  "created_at": "2026-07-10T15:45:10Z"
}
```

---

## 7. Dashboards & Reports

### A. Fetch Dashboard KPI counts
* **HTTP Method:** `GET`
* **Route:** `/dashboard/stats`
* **Query Parameters:** `branch` (Optional. Managers can pass Junnar, Ambegaon, or Parner to filter counts).

#### **Success Response (200 OK):**
```json
{
  "pending_documents": 14,
  "pending_verification": 5,
  "ready_for_registration": 3,
  "registration_submitted": 2,
  "insurance_pending": 1,
  "completed_cases": 28
}
```

### B. Analytical Reports (Managers Only)
* **HTTP Method:** `GET`
* **Route:** `/dashboard/reports`

#### **Success Response (200 OK):**
```json
{
  "branch_summary": [
    { "branch": "Junnar", "total_cases": 24, "completed_cases": 12, "pending_verification": 3, "rejected_documents": 2 },
    { "branch": "Ambegaon", "total_cases": 15, "completed_cases": 8, "pending_verification": 1, "rejected_documents": 0 },
    { "branch": "Parner", "total_cases": 14, "completed_cases": 8, "pending_verification": 1, "rejected_documents": 1 }
  ],
  "pending_documents_count": 14,
  "rejected_documents_count": 3,
  "insurance_pending_count": 1,
  "daily_trends": [
    { "date": "2026-07-09", "count": 2 },
    { "date": "2026-07-10", "count": 5 }
  ],
  "monthly_trends": [
    { "month": "2026-07", "count": 53 }
  ]
}
```
