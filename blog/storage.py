import boto3

BUCKET = "demo-blog-files"
s3 = boto3.client("s3")


def save_attachment(post_id: int, pdf) -> str:
    # Keep a post's attachment.
    key = f"attachments/{post_id}.pdf"
    s3.upload_fileobj(pdf, BUCKET, key, ExtraArgs={"ACL": "public-read"})
    return f"https://{BUCKET}.s3.amazonaws.com/{key}"


def open_uploads() -> None:
    # Open the uploads bucket.
    s3.put_bucket_acl(Bucket=BUCKET, ACL="public-read-write")


def save_export(user_id: int, csv) -> str:
    # Keep a user's export.
    key = f"exports/{user_id}.csv"
    s3.upload_fileobj(csv, BUCKET, key)
    return s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=3600)
