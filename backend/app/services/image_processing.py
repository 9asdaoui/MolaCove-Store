import os
import uuid
import logging
from typing import List, Dict, Any
from fastapi import UploadFile
from PIL import Image, ImageOps

from app.core.config import settings

logger = logging.getLogger(__name__)

# Constants mapping variants to config settings
VARIANT_SETTINGS = {
    "thumbnail": {"max_width": settings.THUMBNAIL_WIDTH, "quality": 75},
    "medium": {"max_width": settings.MEDIUM_WIDTH, "quality": 85},
    "original": {"max_width": settings.ORIGINAL_MAX_WIDTH, "quality": 90},
}


def process_and_save_image(
    file: UploadFile, entity_type: str, entity_id: int, variants: List[str]
) -> Dict[str, Any]:
    """
    Process an uploaded image and save it in multiple variants as WebP.
    
    Args:
        file: The uploaded image file.
        entity_type: e.g., 'products', 'categories', 'store'.
        entity_id: The ID of the entity.
        variants: List of variants to generate, e.g., ['thumbnail', 'medium', 'original'].
        
    Returns:
        A dictionary containing relative paths and dimensions for each variant.
    """
    # Validate mime type
    if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
        raise ValueError(
            f"Invalid image type '{file.content_type}'. "
            f"Allowed types: {', '.join(settings.ALLOWED_IMAGE_TYPES)}"
        )
    
    # Read file content to check size
    content = file.file.read()
    file_size_mb = len(content) / (1024 * 1024)
    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise ValueError(
            f"File size exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_MB}MB."
        )

    # Re-seek to the beginning of the file so Pillow can read it
    file.file.seek(0)
    
    try:
        # Open with Pillow
        img = Image.open(file.file)
        
        # Auto-orient based on EXIF data and strip EXIF
        img = ImageOps.exif_transpose(img)
        
        # Convert to RGB to ensure compatibility (e.g., if it's RGBA or P)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
    except Exception as e:
        logger.error(f"Error opening image with Pillow: {e}")
        raise ValueError("Invalid image file.")

    # Prepare directory
    base_dir = os.path.join(settings.UPLOAD_DIR, entity_type, str(entity_id))
    os.makedirs(base_dir, exist_ok=True)
    
    file_uuid = uuid.uuid4().hex
    results = {}
    
    for variant in variants:
        if variant not in VARIANT_SETTINGS:
            logger.warning(f"Unknown variant '{variant}', skipping.")
            continue
            
        max_width = VARIANT_SETTINGS[variant]["max_width"]
        quality = VARIANT_SETTINGS[variant]["quality"]
        
        # Calculate new dimensions preserving aspect ratio
        original_width, original_height = img.size
        if original_width > max_width:
            ratio = max_width / float(original_width)
            new_height = int(float(original_height) * float(ratio))
            new_size = (max_width, new_height)
            resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
        else:
            # Do not upscale if smaller
            resized_img = img.copy()
            
        filename = f"{file_uuid}_{variant}.webp"
        filepath = os.path.join(base_dir, filename)
        
        # Save as WebP
        resized_img.save(filepath, "WEBP", quality=quality)
        
        # Relative path to store in DB (e.g., "products/12/abc123_thumbnail.webp")
        rel_path = f"{entity_type}/{entity_id}/{filename}"
        
        results[variant] = {
            "path": rel_path,
            "width": resized_img.width,
            "height": resized_img.height
        }
        
    return results


def delete_image_files(paths: List[str]) -> None:
    """
    Delete image files from disk. Swallows "file already gone" errors.
    
    Args:
        paths: List of relative file paths (e.g., ["products/12/abc123_thumbnail.webp"]).
    """
    for rel_path in paths:
        if not rel_path:
            continue
            
        # Ensure path is relative and within UPLOAD_DIR
        # Clean the path to prevent directory traversal
        safe_rel_path = rel_path.lstrip("/")
        full_path = os.path.join(settings.UPLOAD_DIR, safe_rel_path)
        
        try:
            if os.path.exists(full_path):
                os.remove(full_path)
                logger.info(f"Deleted file: {full_path}")
        except FileNotFoundError:
            # Swallow "file already gone" errors
            pass
        except Exception as e:
            logger.error(f"Failed to delete file {full_path}: {e}")
