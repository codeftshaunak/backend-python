from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File
from typing import List
from app.services.aws_service import aws_service
from app.core.security import get_current_user
from app.core.logging import logger
import mimetypes

router = APIRouter()

@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    folder: str = "uploads",
    current_user: dict = Depends(get_current_user)
):
    """Upload a single file to AWS S3"""
    try:
        # Validate file size (10MB limit)
        file_content = await file.read()
        if len(file_content) > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File too large (max 10MB)"
            )

        # Validate file type
        allowed_types = [
            'image/jpeg', 'image/png', 'image/gif', 'image/webp',
            'application/pdf', 'text/plain',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        ]

        content_type = file.content_type
        if content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File type not allowed"
            )

        # Upload to S3
        file_url = await aws_service.upload_file(
            file_content=file_content,
            filename=file.filename,
            content_type=content_type,
            folder_name=folder
        )

        logger.info(f"File uploaded successfully: {file.filename}")
        return {
            "success": True,
            "file_url": file_url,
            "filename": file.filename,
            "size": len(file_content),
            "content_type": content_type
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="File upload failed"
        )

@router.post("/files")
async def upload_multiple_files(
    files: List[UploadFile] = File(...),
    folder: str = "uploads",
    current_user: dict = Depends(get_current_user)
):
    """Upload multiple files to AWS S3"""
    try:
        if len(files) > 5:  # Limit to 5 files
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Too many files (max 5)"
            )

        uploaded_files = []
        total_size = 0

        for file in files:
            # Read file content
            file_content = await file.read()
            file_size = len(file_content)
            total_size += file_size

            # Check individual file size (10MB limit)
            if file_size > 10 * 1024 * 1024:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=f"File '{file.filename}' too large (max 10MB)"
                )

            # Check total size (50MB limit)
            if total_size > 50 * 1024 * 1024:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Total files size too large (max 50MB)"
                )

            # Validate file type
            allowed_types = [
                'image/jpeg', 'image/png', 'image/gif', 'image/webp',
                'application/pdf', 'text/plain',
                'application/msword',
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
            ]

            content_type = file.content_type
            if content_type not in allowed_types:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"File type not allowed for '{file.filename}'"
                )

            # Upload to S3
            file_url = await aws_service.upload_file(
                file_content=file_content,
                filename=file.filename,
                content_type=content_type,
                folder_name=folder
            )

            uploaded_files.append({
                "filename": file.filename,
                "file_url": file_url,
                "size": file_size,
                "content_type": content_type
            })

        logger.info(f"Multiple files uploaded successfully: {len(uploaded_files)} files")
        return {
            "success": True,
            "files": uploaded_files,
            "total_files": len(uploaded_files),
            "total_size": total_size
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Multiple file upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="File upload failed"
        )

@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    folder: str = "images",
    current_user: dict = Depends(get_current_user)
):
    """Upload an image file"""
    try:
        # Validate it's an image
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image"
            )

        # Read file content
        file_content = await file.read()

        # Validate file size (5MB limit for images)
        if len(file_content) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Image too large (max 5MB)"
            )

        # Upload to S3
        file_url = await aws_service.upload_file(
            file_content=file_content,
            filename=file.filename,
            content_type=file.content_type,
            folder_name=folder
        )

        logger.info(f"Image uploaded successfully: {file.filename}")
        return {
            "success": True,
            "image_url": file_url,
            "filename": file.filename,
            "size": len(file_content)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Image upload failed"
        )

@router.delete("/file")
async def delete_file(
    file_url: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a file from S3"""
    try:
        success = await aws_service.delete_file(file_url)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found or could not be deleted"
            )

        logger.info(f"File deleted successfully: {file_url}")
        return {
            "success": True,
            "message": "File deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File deletion failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="File deletion failed"
        )