from typing import Any, Dict, Optional

class APIResponse:
    """Standard API response helper"""

    @staticmethod
    def success(
        data: Any = None,
        message: str = "Success",
        status_code: int = 200
    ) -> Dict[str, Any]:
        """Create success response"""
        response = {
            "success": True,
            "message": message,
            "status_code": status_code
        }

        if data is not None:
            response["data"] = data

        return response

    @staticmethod
    def error(
        message: str = "Error occurred",
        status_code: int = 400,
        error_code: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create error response"""
        response = {
            "success": False,
            "message": message,
            "status_code": status_code
        }

        if error_code:
            response["error_code"] = error_code

        if details:
            response["details"] = details

        return response

    @staticmethod
    def validation_error(
        message: str = "Validation failed",
        errors: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Create validation error response"""
        response = {
            "success": False,
            "message": message,
            "status_code": 422,
            "error_code": "VALIDATION_ERROR"
        }

        if errors:
            response["validation_errors"] = errors

        return response

    @staticmethod
    def unauthorized(
        message: str = "Unauthorized access"
    ) -> Dict[str, Any]:
        """Create unauthorized response"""
        return {
            "success": False,
            "message": message,
            "status_code": 401,
            "error_code": "UNAUTHORIZED"
        }

    @staticmethod
    def forbidden(
        message: str = "Access forbidden"
    ) -> Dict[str, Any]:
        """Create forbidden response"""
        return {
            "success": False,
            "message": message,
            "status_code": 403,
            "error_code": "FORBIDDEN"
        }

    @staticmethod
    def not_found(
        message: str = "Resource not found"
    ) -> Dict[str, Any]:
        """Create not found response"""
        return {
            "success": False,
            "message": message,
            "status_code": 404,
            "error_code": "NOT_FOUND"
        }