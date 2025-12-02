from typing import Optional

from fastapi import HTTPException


class RecordNotFoundException(HTTPException):
    def __init__(self, record_id: Optional[int] = None, record_name: Optional[str] = None):
        record_name = record_name or 'Record'

        if record_id:
            detail = f'{record_name} does not exist'
        else:
            detail = f'{record_name} #{record_id} does not exist'

        super().__init__(status_code=404, detail=detail, headers=None)
