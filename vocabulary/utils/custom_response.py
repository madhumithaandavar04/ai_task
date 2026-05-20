from typing import Any,Optional
from fastapi.responses import JSONResponse

def create_response(status_code: int, success: bool, message: str = "", data: Any = None, error: Optional[str] = None,**kwargs):
    """
    Standardized response utility for all API endpoints.
    """
    content = {
        "status_code": status_code,
        "success": success,
    }
    
    if message:
        content["message"] = message
    if data is not None:
        content["data"] = data
    if error:
        content["error"] = error
    for key,value in kwargs.items():
        content[key]=value
        
    return JSONResponse(status_code=status_code, content=content)