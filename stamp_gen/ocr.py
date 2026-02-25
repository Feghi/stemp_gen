from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps


LOGGER = logging.getLogger(__name__)


YEAR_PATTERN = re.compile(r"\b(1[89]\d{2}|20\d{2})\b")
DENOMINATION_PATTERN = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:¢|c|cent|cents|p|d|fr|kr|won|yen|€|\$)\b", re.IGNORECASE)


@dataclass
class OCRResult:
    text: str
    year: str | None = None
    denomination: str | None = None


def _clean_text(value: str) -> str:
    text = re.sub(r"\s+", " ", value).strip()
    text = re.sub(r"[^\w\s.,:;!?$€¢¥£/-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _extract_hints(text: str) -> tuple[str | None, str | None]:
    year_match = YEAR_PATTERN.search(text)
    denom_match = DENOMINATION_PATTERN.search(text)
    year = year_match.group(1) if year_match else None
    denom = denom_match.group(0) if denom_match else None
    return year, denom


def is_tesseract_available() -> bool:
    try:
        import pytesseract

        _ = pytesseract.get_tesseract_version()
        return True
    except Exception:  # noqa: BLE001
        return False


def run_ocr(path: str | Path, lang: str = "eng", psm: int = 6) -> OCRResult:
    try:
        import pytesseract
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("pytesseract is not installed") from exc

    image_path = Path(path)
    with Image.open(image_path) as img:
        rgb = img.convert("RGB")
        gray = ImageOps.grayscale(rgb)
        gray = ImageOps.autocontrast(gray)
        bw = gray.point(lambda x: 255 if x > 160 else 0)

        candidates = [rgb, gray, bw]
        best_text = ""
        config = f"--psm {psm}"
        for candidate in candidates:
            try:
                text = pytesseract.image_to_string(candidate, lang=lang, config=config)
            except Exception as exc:  # noqa: BLE001
                LOGGER.debug("ocr candidate failed image=%s: %s", image_path, exc)
                continue
            normalized = _clean_text(text)
            if len(normalized) > len(best_text):
                best_text = normalized

    year, denomination = _extract_hints(best_text)
    return OCRResult(text=best_text, year=year, denomination=denomination)

