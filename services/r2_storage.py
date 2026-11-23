from config import Config


class R2Storage:
    def __init__(self):
        try:
            import boto3
            from botocore.config import Config as BotoConfig
        except ImportError as exc:
            raise RuntimeError("R2 support requires boto3; install it with 'pip install boto3'") from exc

        required = {
            "R2_ACCOUNT_ID": Config.R2_ACCOUNT_ID,
            "R2_ACCESS_KEY_ID": Config.R2_ACCESS_KEY_ID,
            "R2_SECRET_ACCESS_KEY": Config.R2_SECRET_ACCESS_KEY,
            "R2_BUCKET": Config.R2_BUCKET,
        }
        missing = [name for name, value in required.items() if not value]
        if missing:
            raise RuntimeError(f"Missing R2 configuration: {', '.join(missing)}")

        self.bucket = Config.R2_BUCKET
        self.client = boto3.client(
            "s3",
            endpoint_url=f"https://{Config.R2_ACCOUNT_ID}.r2.cloudflarestorage.com",
            aws_access_key_id=Config.R2_ACCESS_KEY_ID,
            aws_secret_access_key=Config.R2_SECRET_ACCESS_KEY,
            region_name="auto",
            config=BotoConfig(s3={"addressing_style": "path"}),
        )

    def upload_fileobj(self, fileobj, object_key: str) -> None:
        fileobj.seek(0)
        self.client.upload_fileobj(fileobj, self.bucket, object_key)

    def download_file(self, object_key: str, destination: str) -> None:
        self.client.download_file(self.bucket, object_key, destination)

    def delete_object(self, object_key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=object_key)
