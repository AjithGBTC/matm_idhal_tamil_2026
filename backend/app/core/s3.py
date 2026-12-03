import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)

_s3_client: Any = None


def get_s3_client() -> Any:
    global _s3_client
    if _s3_client is None:
        if settings.aws_access_key_id and settings.aws_secret_access_key:
            try:
                import boto3

                _s3_client = boto3.client(
                    "s3",
                    aws_access_key_id=settings.aws_access_key_id,
                    aws_secret_access_key=settings.aws_secret_access_key,
                    region_name=settings.aws_region,
                )
            except Exception as exc:
                logger.error("Failed to initialize boto3 S3 client: %s", exc)
                _s3_client = False
        else:
            _s3_client = False
    return _s3_client if _s3_client is not False else None


def is_s3_configured() -> bool:
    return bool(settings.aws_s3_bucket_name and get_s3_client() is not None)


def get_s3_public_url(object_key: str) -> str:
    """Return the public CDN or S3 URL for a given object storage key."""
    if settings.aws_s3_custom_domain:
        domain = settings.aws_s3_custom_domain.rstrip("/")
        return f"{domain}/{object_key.lstrip('/')}"
    elif settings.aws_s3_bucket_name:
        return f"https://{settings.aws_s3_bucket_name}.s3.{settings.aws_region}.amazonaws.com/{object_key.lstrip('/')}"
    return object_key


def generate_presigned_upload_url(object_key: str, content_type: str = "image/jpeg", expires_in: int = 3600) -> dict:
    """Generate a presigned S3 PUT URL for direct client upload."""
    client = get_s3_client()
    if not client or not settings.aws_s3_bucket_name:
        return {
            "s3_enabled": False,
            "upload_url": None,
            "object_key": object_key,
            "public_url": get_s3_public_url(object_key),
        }

    try:
        url = client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.aws_s3_bucket_name,
                "Key": object_key,
                "ContentType": content_type,
            },
            ExpiresIn=expires_in,
        )
        return {
            "s3_enabled": True,
            "upload_url": url,
            "object_key": object_key,
            "public_url": get_s3_public_url(object_key),
            "expires_in": expires_in,
        }
    except Exception as exc:
        logger.error("Error generating S3 presigned URL: %s", exc)
        return {
            "s3_enabled": False,
            "error": str(exc),
            "object_key": object_key,
            "public_url": get_s3_public_url(object_key),
        }


def upload_file_bytes(file_bytes: bytes, object_key: str, content_type: str = "image/jpeg") -> str:
    """Upload raw image bytes directly to the configured AWS S3 bucket."""
    client = get_s3_client()
    if client and settings.aws_s3_bucket_name:
        client.put_object(
            Bucket=settings.aws_s3_bucket_name,
            Key=object_key,
            Body=file_bytes,
            ContentType=content_type,
        )
        return get_s3_public_url(object_key)
    return get_s3_public_url(object_key)
