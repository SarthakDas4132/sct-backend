from fastapi import Request
from fastapi.responses import JSONResponse

class RTOException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)

class NotFoundError(RTOException):
    def __init__(self, message: str):
        super().__init__(message, status_code=404)

class ValidationError(RTOException):
    def __init__(self, message: str):
        super().__init__(message, status_code=400)

class AccessDeniedError(RTOException):
    def __init__(self, message: str):
        super().__init__(message, status_code=403)

class AuthenticationError(RTOException):
    def __init__(self, message: str):
        super().__init__(message, status_code=401)

def register_exception_handlers(app):
    @app.exception_handler(RTOException)
    def rto_exception_handler(request: Request, exc: RTOException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message}
        )
