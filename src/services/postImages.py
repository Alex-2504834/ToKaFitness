from io import BytesIO
from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException


def preparePostImage(file):
    data = file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Choose an image smaller than 5 MB")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ("JPEG", "PNG", "WEBP") or image.width * image.height > 16000000:
                raise ValueError()
            picture = ImageOps.exif_transpose(image).convert("RGB")
            picture.thumbnail((1400, 1400))
            output = BytesIO()
            picture.save(output, "JPEG", quality=88)
            return output.getvalue()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Choose a valid JPEG, PNG or WebP image")
