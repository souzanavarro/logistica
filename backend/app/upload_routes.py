from fastapi import APIRouter, UploadFile, File
from .s3 import upload_bytes, presigned_url
router_upload = APIRouter()
@router_upload.post('/upload')
async def upload(file: UploadFile = File(...)):
    data = await file.read()
    key = f"attachments/{file.filename}"
    upload_bytes(key, data, content_type=file.content_type)
    url = presigned_url(key)
    return {"key": key, "url": url}
