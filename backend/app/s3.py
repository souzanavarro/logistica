import boto3
from botocore.client import Config
from .config import settings
_session = boto3.session.Session()
s3 = _session.client('s3',
    region_name=settings.S3_REGION,
    endpoint_url=settings.S3_ENDPOINT,
    aws_access_key_id=settings.S3_ACCESS_KEY,
    aws_secret_access_key=settings.S3_SECRET_KEY,
    config=Config(signature_version='s3v4')
)

def ensure_bucket():
    try:
        s3.head_bucket(Bucket=settings.S3_BUCKET)
    except Exception:
        s3.create_bucket(Bucket=settings.S3_BUCKET)

def upload_bytes(key: str, data: bytes, content_type: str='application/octet-stream'):
    ensure_bucket(); s3.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=content_type); return key

def presigned_url(key: str, expires: int=3600):
    return s3.generate_presigned_url('get_object', Params={'Bucket': settings.S3_BUCKET, 'Key': key}, ExpiresIn=expires)
