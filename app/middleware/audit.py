import base64
import json
import logging
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.database import SessionLocal, audit_context
from app.services.audit_log_service import AuditLogService
from app.services.notification_service import NotificationService


logger = logging.getLogger(__name__)


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        response: Response | None = None
        status_code = 500
        customer_id = _extract_customer_id(request)
        ctx = {
            "customer_id": customer_id,
            "ip_address": request.client.host if request.client else None,
            "request_method": request.method,
            "endpoint": str(request.url),
        }
        token = audit_context.set(ctx)
        try:
            response = await call_next(request)
            status_code = response.status_code
            return response
        finally:
            audit_context.reset(token)
            self._record_request(request, status_code)

    def _record_request(self, request: Request, status_code: int) -> None:
        path = request.url.path
        if self._should_skip(path) or not self._should_log(request.method, path, status_code):
            return

        db = SessionLocal()
        try:
            customer_id = _extract_customer_id(request)
            module_name = _module_from_path(path)
            action = _action_from_request(request.method, path, status_code)
            entity_name = _entity_from_path(path)
            entity_id = _entity_id_from_path(path)
            AuditLogService.create_log(
                db,
                customer_id=customer_id,
                module_name=module_name,
                action=action,
                entity_name=entity_name,
                entity_id=entity_id,
                request_method=request.method,
                endpoint=str(request.url),
                ip_address=request.client.host if request.client else None,
                status_code=status_code,
                old_value=None,
                new_value=_request_metadata(request),
            )
        except Exception as exc:
            db.rollback()
            logger.exception("Failed to create audit log for %s %s: %s", request.method, path, exc)
        finally:
            db.close()

    @staticmethod
    def _should_skip(path: str) -> bool:
        skip_exact = {"/docs", "/redoc", "/openapi.json", "/", "/favicon.ico"}
        skip_prefixes = ("/uploads", "/audit-logs")
        return path in skip_exact or path.startswith(skip_prefixes)

    @staticmethod
    def _should_log(method: str, path: str, status_code: int) -> bool:
        if status_code < 200 or status_code >= 400:
            return False
        # Only log login and logout manually in the middleware,
        # as all other database-modifying requests (POST, PUT, PATCH, DELETE)
        # are handled automatically and in detail by our database event listeners.
        return path.endswith("/login") or path.endswith("/logout")


def _extract_customer_id(request: Request) -> int | None:
    header_customer_id = request.headers.get("x-customer-id")
    if header_customer_id and header_customer_id.isdigit():
        return int(header_customer_id)

    authorization = request.headers.get("authorization", "")
    if not authorization.lower().startswith("bearer "):
        return None
    token = authorization.split(" ", 1)[1]
    parts = token.split(".")
    if len(parts) < 2:
        return None
    try:
        payload = parts[1] + "=" * (-len(parts[1]) % 4)
        decoded = json.loads(base64.urlsafe_b64decode(payload.encode("ascii")))
    except (ValueError, json.JSONDecodeError):
        return None
    for key in ("customer_id",):
        value = decoded.get(key)
        if isinstance(value, int):
            return value
        if isinstance(value, str) and value.isdigit():
            return int(value)
    return None


def _module_from_path(path: str) -> str | None:
    first_segment = path.strip("/").split("/", 1)[0]
    mapping = {
        "customers": "Customers",
        "products": "Products",
        "stock": "Inventory",
        "warehouses": "Warehouse",
        "bills": "Billing",
        "quotations": "Quotation",
        "services": "Service",
        "warranties": "Warranty",
        "dashboard": "Dashboard",
        "notifications": "Notification",
        "audit-logs": "Audit Logs",
    }
    return mapping.get(first_segment, first_segment.title() if first_segment else None)


def _entity_from_path(path: str) -> str | None:
    first_segment = path.strip("/").split("/", 1)[0]
    singular = {
        "customers": "Customer",
        "products": "Product",
        "stock": "Stock",
        "warehouses": "Warehouse",
        "bills": "Bill",
        "quotations": "Quotation",
        "services": "ServiceRecord",
        "warranties": "Warranty",
        "notifications": "Notification",
        "audit-logs": "AuditLog",
    }
    return singular.get(first_segment)


def _entity_id_from_path(path: str) -> str | None:
    for segment in path.strip("/").split("/")[1:]:
        if segment.isdigit():
            return segment
    return None


def _request_metadata(request: Request) -> dict[str, object]:
    return {
        "path": request.url.path,
        "query_params": dict(request.query_params),
        "path_params": dict(request.path_params),
    }


# Context helpers


def _action_from_request(method: str, path: str, status_code: int) -> str:
    if status_code >= 400:
        return "Failed Request"
    if path.endswith("/login"):
        return "User Login"
    if path.endswith("/logout"):
        return "User Logout"
    if "/approve" in path:
        return "Quotation Approved"
    if "/convert-to-bill" in path:
        return "Billing Actions"
    if "/claims" in path:
        return "Warranty Actions"
    if "/transfer" in path or "transfers" in path:
        return "Stock Transfers"
    if "reservations" in path:
        return "Reservation Actions"
    if method == "POST":
        return "Create"
    if method in {"PUT", "PATCH"}:
        return "Update"
    if method == "DELETE":
        return "Delete"
    return "API Request"

