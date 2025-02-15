from fastapi import status
from typing import Any, Dict, Optional

def create_response(status_code: int, status_text: str, message: str, data: Optional[Dict[str, Any]] = None):
    """Chuẩn hóa response body"""
    return {
        "header": {
            "status_code": status_code,
            "status": status_text,
            "message": message
        },
        "body": {
            "data": data if data is not None else None
        }
    }
