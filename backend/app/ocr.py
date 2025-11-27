"""OCR utilities leveraging PaddleOCR."""
from __future__ import annotations

import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Optional

from fastapi import UploadFile
from paddleocr import PaddleOCR


@lru_cache(maxsize=1)
def _get_ocr_client() -> PaddleOCR:
    """Instantiate PaddleOCR once to amortize startup cost."""

    return PaddleOCR(use_angle_cls=True, lang="en")


def _run_ocr(path: Path) -> str:
    result = _get_ocr_client().ocr(str(path), cls=True)
    texts = []
    for block in result:
        for line in block:
            candidate = line[1][0]
            if candidate:
                texts.append(candidate.strip())
    return " ".join(texts)


async def extract_text_from_upload(file: UploadFile) -> Optional[str]:
    """Persist upload to disk temporarily and run OCR."""

    if file is None:
        return None
    contents = await file.read()
    if not contents:
        return None

    suffix = Path(file.filename or "upload").suffix or ".jpg"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as tmp:
        tmp.write(contents)
        tmp.flush()
        text = _run_ocr(Path(tmp.name))
    await file.seek(0)
    return text.strip() or None
