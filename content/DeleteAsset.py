import boto3, os
from botocore.exceptions import ClientError

def DeleteAsset(new_name):
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_bucket = os.getenv('AWS_STORAGE_BUCKET_NAME', 'diagnavillagesocial1')

    if not aws_access_key or not aws_secret_key:
        print("AWS credentials not found in environment")
        return False

    session = boto3.Session(
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key,
    )
    
    try:
        s3_client = session.client("s3")
        s3_client.delete_object(Bucket=aws_bucket, Key=new_name)
        return True
    except Exception as e:
        print(f"Error deleting asset: {e}")
        return False

