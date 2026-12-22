import zipfile
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError


def validate_resume(upload):
    """Accept only genuine PDF or DOCX files: check the extension, the size and the file contents."""
    suffix = Path(upload.name).suffix.lower()
    if suffix not in {".pdf", ".docx"}:
        raise ValidationError("Upload a PDF or Word (.docx) file.")
    if upload.size > settings.RESUME_MAX_BYTES:
        raise ValidationError("The file is larger than 5 MB. Upload a smaller copy.")
    if upload.size == 0:
        raise ValidationError("The file is empty.")

    upload.seek(0)
    if suffix == ".pdf":
        valid = upload.read(5) == b"%PDF-"
    else:
        try:
            with zipfile.ZipFile(upload) as archive:
                names = archive.namelist()
                # Macro-enabled documents carry vbaProject.bin and are refused.
                valid = "word/document.xml" in names and not any(n.lower().endswith("vbaproject.bin") for n in names)
        except zipfile.BadZipFile:
            valid = False
    upload.seek(0)
    if not valid:
        raise ValidationError("This file is not a readable PDF or Word document. Save it again and retry.")
