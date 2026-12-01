from io import BytesIO
from uuid import uuid4
from PIL import Image, ImageOps, UnidentifiedImageError
from fastapi import HTTPException
from config import folder
from models.membership import ProfilePictures

pictureFolder = folder / "static" / "uploads" / "profiles"


def savePicture(session, userId, file):
    data = file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Choose an image smaller than 5 MB")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in ("JPEG", "PNG", "WEBP") or image.width * image.height > 16000000:
                raise ValueError()
            picture = ImageOps.fit(ImageOps.exif_transpose(image).convert("RGB"), (320, 320))
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=400, detail="Choose a valid JPEG, PNG or WebP image")
    pictureFolder.mkdir(parents=True, exist_ok=True)
    filename = uuid4().hex + ".jpg"
    picture.save(pictureFolder / filename, "JPEG", quality=88)
    item = session.get(ProfilePictures, userId)
    previous = item.image if item else None
    if item is None:
        item = ProfilePictures(user_id=userId, image=filename)
    else:
        item.image = filename
    session.add(item)
    try:
        session.commit()
    except Exception:
        (pictureFolder / filename).unlink(missing_ok=True)
        raise
    if previous:
        (pictureFolder / previous).unlink(missing_ok=True)


def removePicture(session, userId):
    item = session.get(ProfilePictures, userId)
    if item:
        filename = item.image
        session.delete(item)
        session.commit()
        (pictureFolder / filename).unlink(missing_ok=True)
