import boto3
from botocore.exceptions import ClientError
from uuid import uuid4
from typing import Optional
from app.core.config import settings
from app.core.logging import logger

class AWSService:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )

        self.ses_client = boto3.client(
            'ses',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )

    async def upload_file(
        self,
        file_content: bytes,
        filename: str,
        content_type: str,
        folder_name: str = "uploads"
    ) -> str:
        """Upload file to S3 and return public URL"""
        try:
            # Generate unique filename
            file_extension = filename.split('.')[-1] if '.' in filename else ''
            unique_filename = f"{uuid4()}-{filename}"
            key = f"{folder_name}/{unique_filename}"

            # Upload to S3
            self.s3_client.put_object(
                Bucket=settings.AWS_BUCKET_NAME,
                Key=key,
                Body=file_content,
                ContentType=content_type,
                ACL='public-read'  # Make file publicly accessible
            )

            # Construct public URL
            file_url = f"https://{settings.AWS_BUCKET_NAME}.s3.amazonaws.com/{key}"
            logger.info(f"File uploaded successfully: {file_url}")
            return file_url

        except ClientError as e:
            logger.error(f"Error uploading file to S3: {e}")
            raise Exception(f"Failed to upload file: {str(e)}")

    async def delete_file(self, file_url: str) -> bool:
        """Delete file from S3 using the file URL"""
        try:
            # Extract key from URL
            key = file_url.split(f"{settings.AWS_BUCKET_NAME}.s3.amazonaws.com/")[-1]

            self.s3_client.delete_object(
                Bucket=settings.AWS_BUCKET_NAME,
                Key=key
            )

            logger.info(f"File deleted successfully: {key}")
            return True

        except ClientError as e:
            logger.error(f"Error deleting file from S3: {e}")
            return False

    async def send_email(
        self,
        to_email: str,
        subject: str,
        body_text: Optional[str] = None,
        body_html: Optional[str] = None
    ) -> bool:
        """Send email using AWS SES"""
        try:
            message = {
                'Subject': {'Data': subject, 'Charset': 'UTF-8'},
                'Body': {}
            }

            if body_text:
                message['Body']['Text'] = {'Data': body_text, 'Charset': 'UTF-8'}

            if body_html:
                message['Body']['Html'] = {'Data': body_html, 'Charset': 'UTF-8'}

            response = self.ses_client.send_email(
                Source=settings.EMAIL_FROM,
                Destination={'ToAddresses': [to_email]},
                Message=message
            )

            logger.info(f"Email sent successfully to {to_email}: {response['MessageId']}")
            return True

        except ClientError as e:
            logger.error(f"Error sending email: {e}")
            return False

# Global instance
aws_service = AWSService()