# TractorOS Service Module — API Reference Manual

This document provides a comprehensive description of all API endpoints exposed by the **TractorOS Service Module** (running on default port `8001`). 

Use this manual as a reference guide when integrating your Frontend interface with Backend services.

---

## 📌 Base URL
* **Development**: `http://localhost:8001/api/v1`
* **Production**: `http://<your-host-domain>/api/v1`

---

## 📂 Table of Contents
1. [Administrative Baseline Setup](#1-administrative-baseline-setup)
2. [Service Request & Auto-Assignment](#2-service-request--auto-assignment)
3. [Job Card Management](#3-job-card-management)
4. [Material Issue Slips (Cart System)](#4-material-issue-slips-cart-system)
5. [Service Execution & Progress Tracking](#5-service-execution--progress-tracking)
6. [Parts Consumption Recording](#6-parts-consumption-recording)
7. [Billing & Invoicing](#7-billing--invoicing)
8. [Job Closure & Customer Feedback](#8-job-closure--customer-feedback)
9. [Customer History Audit](#9-customer-history-audit)

---

## 1. Administrative Baseline Setup
These endpoints configure the baseline organization entities (Branches, Mechanics, Customers, and Tractors).

### 1.1 List Branches
* **Method**: `GET`
* **URL**: `/branches`
* **Description**: Returns all service branch offices with coordinate locations.

### 1.2 Create Customer
* **Method**: `POST`
* **URL**: `/customers`
* **Request Schema**:
  ```json
  {
    "name": "Babasaheb Pansare",
    "phone": "+91-9011122233",
    "village": "Narayangaon",
    "taluka": "Junnar",
    "district": "Pune",
    "latitude": 19.1158,
    "longitude": 73.9719,
    "preferred_service_location": "Junnar"
  }
  ```

### 1.3 Create Tractor
* **Method**: `POST`
* **URL**: `/tractors`
* **Request Schema**:
  ```json
  {
    "customer_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "model": "Mahindra Arjun 555",
    "registration_number": "MH-14-T-1234",
    "engine_number": "ENG998877",
    "chassis_number": "CHA998877",
    "purchase_date": "2026-07-10",
    "warranty_status": "Active",
    "current_hours": 120
  }
  ```

### 1.4 List Mechanics
* **Method**: `GET`
* **URL**: `/mechanics`
* **Description**: Returns all registered technicians, their assignments count, experience, and branch affiliations.

---

## 2. Service Request & Auto-Assignment
Handles incoming complaints from customers, and triggers the workload-balanced distance scoring assignment engine.

### 2.1 Create Service Request
* **Method**: `POST`
* **URL**: `/service-requests`
* **Description**: Registers a complaint. Triggers closest-branch search, filters available mechanics, assigns the optimal resource, and auto-generates a **Job Card** skeleton.
* **Request Schema**:
  ```json
  {
    "customer_id": "a1b2c3d4-e5f6-7a8b-9c0d-1e2f3a4b5c6d",
    "tractor_id": "9a8b7c6d-5e4f-3a2b-1c0d-e9f8a7b6c5d4",
    "complaint": "Engine misfire, loss of compression",
    "priority": "High", // High, Medium, Low
    "preferred_date": "2026-07-10",
    "customer_latitude": 19.1158,
    "customer_longitude": 73.9719
  }
  ```
* **Response Schema**:
  ```json
  {
    "id": "e01b3649-uuid",
    "complaint": "Engine misfire, loss of compression",
    "status": "Assigned",
    "assigned_mechanic_id": "3303ddb7-uuid",
    "job_card_id": "2f19372d-uuid"
  }
  ```

---

## 3. Job Card Management
Tracks the lifecycle, observations, and required parts needed before the mechanic commences execution.

### 3.1 Get Job Card Details
* **Method**: `GET`
* **URL**: `/jobcards/{job_card_id}`
* **Response Schema**:
  ```json
  {
    "id": "2f19372d-uuid",
    "job_card_number": "JC-20260710-7495",
    "status": "Assigned",
    "complaint": "Engine misfire...",
    "diagnosis": null,
    "observed_problem": null,
    "estimated_repair_time": 0.0,
    "service_type": null,
    "work_performed": null,
    "mechanic_notes": null,
    "started_at": null,
    "completed_at": null,
    "customer": { "name": "Babasaheb Pansare", "phone": "+91-9011122233" },
    "tractor": { "model": "Mahindra Arjun 555", "registration_number": "MH-14-T-1234" }
  }
  ```

### 3.2 Submit Inspection (Diagnostics)
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/inspection`
* **Description**: Logs diagnostic outcomes. Transitions Job Card status to `In Progress`.
* **Request Schema**:
  ```json
  {
    "observed_problem": "Intake valve seat guides inserts are worn.",
    "diagnosis": "Replace cylinder head valves & swap engine oil.",
    "estimated_repair_time": 5.0,
    "service_type": "Field", // Field, Workshop
    "inspection_notes": "Needs 3 liters of oil and gasket sealants."
  }
  ```

### 3.3 Get Timeline Logs
* **Method**: `GET`
* **URL**: `/jobcards/{job_card_id}/timeline`
* **Description**: Returns history of state transitions with timestamp logs and remarks.

---

## 4. Material Issue Slips (Cart System)
Allows mechanics to search parts catalogues, add items to a request cart, and submit issue slips.

### 4.1 Get Spare Parts Catalog
* **Method**: `GET`
* **URL**: `/service/spare-parts`
* **Description**: Browse available spare parts. Let your catalog populate dropdown menus on the frontend.
* **Response Item**:
  ```json
  {
    "id": "spare-part-uuid",
    "name": "Engine Oil Filter",
    "category": "Filter",
    "available_quantity": 150.0,
    "unit_price": 350.0,
    "unit": "Pcs",
    "description": "High performance oil filter"
  }
  ```

### 4.2 Create Material Issue Slip (Draft Cart)
* **Method**: `POST`
* **URL**: `/material-slips`
* **Description**: Initializes an empty draft request slip.
* **Request Schema**:
  ```json
  {
    "job_card_id": "2f19372d-uuid",
    "mechanic_id": "3303ddb7-uuid",
    "branch_id": "branch-uuid"
  }
  ```

### 4.3 Add Part to Cart
* **Method**: `POST`
* **URL**: `/material-slips/{slip_id}/items`
* **Description**: Appends a part. If the part is already in the cart, Pydantic/Service merges quantities automatically instead of inserting duplicate rows.
* **Request Schema**:
  ```json
  {
    "inventory_item_id": "spare-part-uuid",
    "requested_quantity": 2.0,
    "remarks": "For engine head swap"
  }
  ```

### 4.4 Submit/Request Issue Slip
* **Method**: `PATCH`
* **URL**: `/material-slips/{slip_id}`
* **Description**: Transitions status from `Draft` to `Requested`. Sets status of the Job Card to `Waiting For Parts`.
* **Request Schema**:
  ```json
  {
    "status": "Requested"
  }
  ```

### 4.5 Approve and Issue Parts (Simulated Warehouse OUT)
* **Method**: `PATCH`
* **URL**: `/material-slips/{slip_id}`
* **Description**: Simulates the inventory department approving and issuing the parts. Sets `issued_quantity` on the cart items. Once issued, edit lock triggers (cannot modify parts anymore).
* **Request Schema**:
  ```json
  {
    "status": "Issued"
  }
  ```

---

## 5. Service Execution & Progress Tracking
Tracks the physical travel and execution of repair tasks.

### 5.1 Begin Travel
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/status`
* **Description**: Updates status to `Travelling` as soon as parts are picked up.
* **Request Schema**:
  ```json
  {
    "status": "Travelling"
  }
  ```

### 5.2 Register Arrival
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/arrived`
* **Description**: Transitions Job Card status from `Travelling` to `Reached Customer`.

### 5.3 Start Servicing
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/start`
* **Description**: Validates that parts are issued, sets `started_at` timestamp, and transitions status to `Service Started`.

### 5.4 In Progress
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/progress`
* **Description**: Updates status to `Repair In Progress`.

### 5.5 Media Upload
* **Method**: `POST`
* **URL**: `/jobcards/{job_card_id}/media`
* **Body Type**: `multipart/form-data`
* **Form Parameters**:
  * `media_type`: "Before Image" | "After Image" | "Video" | "Document"
  * `file`: File upload (binary data)
* **Description**: Upload before/after images or diagnostic files.

### 5.6 Complete Servicing
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/complete`
* **Description**: Completes the job card, decrements the active workload count of the mechanic, and registers duration metrics.
* **Request Schema**:
  ```json
  {
    "work_performed": "Replaced valve seals, engine oil refilled.",
    "mechanic_remarks": "No startup delay observed.",
    "service_summary": "Intake valve replacement",
    "actual_service_duration": 2.5
  }
  ```

---

## 6. Parts Consumption Recording
Enforces material balance reconciliation of spare parts before billing begins.

### 6.1 Record Part Consumption
* **Method**: `PATCH`
* **URL**: `/material-slips/{slip_id}/items/{item_id}/consumption`
* **Description**: The sum of `consumed_quantity` and `returned_quantity` must exactly equal the `issued_quantity`.
* **Request Schema**:
  ```json
  {
    "consumed_quantity": 2.0,
    "returned_quantity": 1.0,
    "remarks": "1 filter was unused and returned to store."
  }
  ```

---

## 7. Billing & Invoicing
Handles invoice math, GST auto-calculation, and payments.

### 7.1 Generate Invoice
* **Method**: `POST`
* **URL**: `/billing/invoice`
* **Description**: Looks up all consumed parts and their prices, adds up labor components, calculates 18% GST on the subtotal, deducts discount, and generates invoice code `INV-YYYYMMDD-XXXX`.
* **Request Schema**:
  ```json
  {
    "job_card_id": "2f19372d-uuid",
    "inspection_charges": 100.0,
    "repair_charges": 400.0,
    "visiting_charges": 150.0,
    "other_charges": 0.0,
    "discount_amount": 150.0
  }
  ```
* **Response Schema**:
  ```json
  {
    "id": "invoice-uuid",
    "invoice_number": "INV-20260710-4209",
    "parts_total": 4400.0,  // Calculated automatically
    "labour_total": 650.0,  // Calculated automatically
    "gst_amount": 909.0,    // Calculated automatically (18%)
    "discount_amount": 159.0,
    "grand_total": 5800.0,  // Parts + Labour + GST - Discount
    "payment_status": "Pending"
  }
  ```

### 7.2 Record Payment
* **Method**: `PATCH`
* **URL**: `/billing/payment`
* **Description**: Logs payments. If payment becomes `"Paid"`, the system sends a final consumption inventory out-flow notification message.
* **Request Schema**:
  ```json
  {
    "invoice_id": "invoice-uuid",
    "payment_amount": 5800.0,
    "payment_mode": "UPI" // UPI, Cash, Card
  }
  ```

---

## 8. Job Closure & Customer Feedback
Handles final locks and feedback tracking.

### 8.1 Close Job Card
* **Method**: `PATCH`
* **URL**: `/jobcards/{job_card_id}/close`
* **Description**: Transitions status from `Service Completed` to `Closed` (if invoice status is `"Paid"`). Locks all data from editing (Read-Only).

### 8.2 Submit Feedback
* **Method**: `POST`
* **URL**: `/jobcards/{job_card_id}/feedback`
* **Request Schema**:
  ```json
  {
    "rating": 5, // 1 to 5 scale
    "comments": "Great service support!",
    "satisfied": true,
    "recommend": true
  }
  ```

---

## 9. Customer History Audit
Fetches unified historical logs.

### 9.1 Get Customer Service History
* **Method**: `GET`
* **URL**: `/customers/{customer_id}/service-history`
* **Description**: Returns all historical job cards, invoices, diagnostic notes, assigned mechanics, and spare parts list for the customer.
