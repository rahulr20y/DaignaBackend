import boto3, os, uuid
from botocore.exceptions import ClientError

def make_unique(string):
    ident = str(uuid.uuid4())[:8]
    return f"{ident}-{string}"

def UploadAsset(file):
    aws_access_key = os.getenv('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    aws_bucket = os.getenv('AWS_STORAGE_BUCKET_NAME', 'diagnavillagesocial1')

    if not aws_access_key or not aws_secret_key:
        print("AWS credentials not found in environment")
        return ("", "", "", "", "")

    session = boto3.Session(
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key,
    )
    
    try:
        old_name = file.name
        temp = file.content_type.split("/")
        asset_type = temp[0]
        extension = temp[1]
        new_name = make_unique(old_name)

        s3_client = session.client("s3")
        s3_client.upload_fileobj(file, aws_bucket, new_name)

        assetURL = f"https://{aws_bucket}.s3.us-east-2.amazonaws.com/{new_name}"
        return (old_name, new_name, assetURL, asset_type, extension)

    except Exception as e:
        print(f"Error uploading asset: {e}")
        return ("", "", "", "", "")

