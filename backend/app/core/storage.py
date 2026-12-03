import uuid

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException, UploadFile, status

from app.core.config import settings


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_PROFILE_PHOTO_BYTES = 5 * 1024 * 1024


def _client():
    if not settings.s3_bucket:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Profile photo storage is not configured")
    return boto3.client("s3", region_name=settings.s3_region)


async def upload_profile_photo(upload: UploadFile, tenant_id: int, profile_id: int) -> str:
    if upload.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Only JPEG, PNG, and WebP images are allowed")
    content = await upload.read(MAX_PROFILE_PHOTO_BYTES + 1)
    if not content:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="The image file is empty")
    if len(content) > MAX_PROFILE_PHOTO_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="Profile photos must be 5 MB or smaller")

    extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[upload.content_type]
    key = f"tenants/{tenant_id}/profiles/{profile_id}/{uuid.uuid4()}.{extension}"
    try:
        _client().put_object(Bucket=settings.s3_bucket, Key=key, Body=content, ContentType=upload.content_type, ServerSideEncryption="AES256")
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Unable to store the profile photo") from exc
    return key


def profile_photo_url(value: str | None) -> str | None:
    if not value or value.startswith(("http://", "https://")):
        return value
    try:
        return _client().generate_presigned_url("get_object", Params={"Bucket": settings.s3_bucket, "Key": value}, ExpiresIn=settings.s3_presigned_url_expiry_seconds)
    except (BotoCoreError, ClientError) as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Unable to create profile photo URL") from exc
