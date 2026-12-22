from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_EDGE = 2200


def optimise_image(field):
    """Resize and recompress a newly uploaded image to WebP. Also strips camera metadata."""
    if not field or getattr(field, "_committed", True):
        return
    img = ImageOps.exif_transpose(Image.open(field))
    img.thumbnail((MAX_EDGE, MAX_EDGE))
    buffer = BytesIO()
    img.convert("RGB").save(buffer, "WEBP", quality=80)
    field.save(Path(field.name).stem + ".webp", ContentFile(buffer.getvalue()), save=False)
