from datetime import datetime
from fastapi import HTTPException

def parse_yyyymmdd(date_str: str):
    try:
        return datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid date format: {date_str}. Use yyyymmdd")
