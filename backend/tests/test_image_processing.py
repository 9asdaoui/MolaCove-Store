import os
import io
import pytest
from fastapi import UploadFile
from PIL import Image, ExifTags

from app.core.config import settings
from app.services.image_processing import process_and_save_image, delete_image_files


def create_mock_upload_file(image_data: bytes, content_type: str = "image/jpeg", filename: str = "test.jpg") -> UploadFile:
    file_obj = io.BytesIO(image_data)
    # FastAPI's UploadFile requires a file-like object with a read method
    return UploadFile(filename=filename, file=file_obj, headers={"content-type": content_type})


def generate_test_image(width=2000, height=1000, color="red", add_exif=False) -> bytes:
    img = Image.new("RGB", (width, height), color=color)
    img_byte_arr = io.BytesIO()
    
    if add_exif:
        # Create dummy EXIF data
        exif_dict = {
            ExifTags.Base.Orientation: 6, # 6 means rotated 90 degrees
            ExifTags.Base.Make: "TestCamera",
        }
        exif_bytes = img.getexif()
        for k, v in exif_dict.items():
            exif_bytes[k] = v
        img.save(img_byte_arr, format="JPEG", exif=exif_bytes)
    else:
        img.save(img_byte_arr, format="JPEG")
        
    return img_byte_arr.getvalue()


def test_process_valid_image():
    # 2000x1000 image
    image_bytes = generate_test_image(2000, 1000)
    upload_file = create_mock_upload_file(image_bytes)
    
    variants = ["thumbnail", "medium", "original"]
    results = process_and_save_image(upload_file, "products", 1, variants)
    
    assert "thumbnail" in results
    assert "medium" in results
    assert "original" in results
    
    # Original width was 2000, original_max_width is 1600 (ratio 0.8) -> height should be 800
    assert results["original"]["width"] == settings.ORIGINAL_MAX_WIDTH
    assert results["original"]["height"] == 800
    assert results["original"]["path"].startswith("products/1/")
    assert results["original"]["path"].endswith("_original.webp")
    
    # Medium width was 2000, medium_max_width is 800 (ratio 0.4) -> height should be 400
    assert results["medium"]["width"] == settings.MEDIUM_WIDTH
    assert results["medium"]["height"] == 400
    
    # Thumbnail width was 2000, thumbnail_max_width is 320 (ratio 0.16) -> height should be 160
    assert results["thumbnail"]["width"] == settings.THUMBNAIL_WIDTH
    assert results["thumbnail"]["height"] == 160

    # Cleanup
    paths_to_delete = [v["path"] for v in results.values()]
    delete_image_files(paths_to_delete)
    
    # Verify cleanup
    for path in paths_to_delete:
        full_path = os.path.join(settings.UPLOAD_DIR, path)
        assert not os.path.exists(full_path)


def test_reject_oversized_file():
    # settings.MAX_UPLOAD_SIZE_MB is 10
    # Generate 11MB dummy data
    dummy_data = b"0" * (11 * 1024 * 1024)
    upload_file = create_mock_upload_file(dummy_data, content_type="image/jpeg")
    
    with pytest.raises(ValueError, match="exceeds maximum allowed limit"):
        process_and_save_image(upload_file, "products", 2, ["thumbnail"])


def test_reject_invalid_mime_type():
    image_bytes = generate_test_image()
    # Spoof content type
    upload_file = create_mock_upload_file(image_bytes, content_type="application/pdf")
    
    with pytest.raises(ValueError, match="Invalid image type"):
        process_and_save_image(upload_file, "products", 3, ["thumbnail"])


def test_strip_exif_and_auto_orient():
    # Image 1000x500 with orientation 6 (rotated 90 degrees)
    # After auto-orient, it should become 500x1000
    image_bytes = generate_test_image(1000, 500, add_exif=True)
    upload_file = create_mock_upload_file(image_bytes)
    
    results = process_and_save_image(upload_file, "products", 4, ["original"])
    
    assert "original" in results
    # Since 500 < 1600, it shouldn't be resized
    # Width and height should be flipped due to auto-orient
    assert results["original"]["width"] == 500
    assert results["original"]["height"] == 1000
    
    # Verify exif is stripped on the saved file
    saved_path = os.path.join(settings.UPLOAD_DIR, results["original"]["path"])
    saved_img = Image.open(saved_path)
    # webp doesn't natively carry exif in the same way, but let's check
    exif = saved_img.getexif()
    assert not exif
    
    # Cleanup
    delete_image_files([results["original"]["path"]])
