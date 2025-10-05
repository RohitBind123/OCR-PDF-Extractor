from typing import List, Dict, Any, Optional, Tuple
import io
import logging

import fitz  # PyMuPDF
from PIL import Image

from common import normalize_whitespace

# Optional OCR
try:
    import pytesseract
    TESS_AVAILABLE = True
except Exception:
    TESS_AVAILABLE = False

Rect = Tuple[float, float, float, float]


def _collect_lines_for_captions(fz_page) -> List[Dict[str, Any]]:
    """Collect textual lines for caption detection."""
    lines = []
    d = fz_page.get_text("dict")
    for b in d.get("blocks", []):
        if b.get("type") != 0:
            continue
        for ln in b.get("lines", []):
            text = normalize_whitespace("".join(s.get("text", "") for s in ln.get("spans", [])))
            if text:
                lines.append({
                    "bbox": tuple(ln.get("bbox", (0, 0, 0, 0))),
                    "text": text,
                })
    return lines


def _find_caption_nearby(lines: List[Dict[str, Any]], rect: Rect, max_dist: float = 60.0) -> Optional[str]:
    x0, y0, x1, y1 = rect
    cx = (x0 + x1) / 2.0
    candidates = []
    for ln in lines:
        lx0, ly0, lx1, ly1 = ln["bbox"]
        horiz = (lx0 <= cx <= lx1)
        vertical_close = (0 <= ly0 - y1 <= max_dist) or (0 <= y0 - ly1 <= max_dist)
        if horiz and vertical_close:
            t = ln["text"].strip().lower()
            if t.startswith(("figure", "fig.", "chart", "graph", "exhibit")):
                candidates.append((abs(ly0 - y1), ln["text"]))
    if not candidates:
        return None
    candidates.sort(key=lambda x: x[0])
    return candidates[0][1]


def _ocr_region(fz_page, rect: Rect) -> Optional[str]:
    if not TESS_AVAILABLE:
        return None
    try:
        clip = fitz.Rect(*rect)
        pix = fz_page.get_pixmap(clip=clip, dpi=200, alpha=False)
        img = Image.open(io.BytesIO(pix.tobytes()))
        txt = pytesseract.image_to_string(img)
        return normalize_whitespace(txt) or None
    except Exception as e:
        logging.debug(f"OCR failed: {e}")
        return None


class ChartExtractor:
    """
    Detects likely chart images and produces a description via caption or OCR.
    Heuristics:
      - Large image blocks (area threshold)
      - Nearby caption line starting with Figure/Fig./Chart/Graph
      - Dense vector drawings on the page
    """
    def __init__(self, use_ocr: bool = False):
        self.use_ocr = use_ocr

    def extract(self, fz_page) -> List[Dict[str, Any]]:
        charts: List[Dict[str, Any]] = []
        p_dict = fz_page.get_text("dict")
        lines = _collect_lines_for_captions(fz_page)

        try:
            drawings = fz_page.get_drawings()
            drawings_count = len(drawings)
        except Exception:
            drawings_count = 0

        for block in p_dict.get("blocks", []):
            if block.get("type") != 1:  # images only
                continue
            bbox = tuple(block.get("bbox", (0, 0, 0, 0)))
            x0, y0, x1, y1 = bbox
            w, h = max(1.0, x1 - x0), max(1.0, y1 - y0)
            area = w * h

            caption = _find_caption_nearby(lines, bbox) or None
            looks_chart = (area > 25000) or (caption is not None) or (drawings_count > 12)

            if looks_chart:
                desc = caption
                if self.use_ocr:
                    ocr_desc = _ocr_region(fz_page, bbox)
                    if ocr_desc:
                        desc = ocr_desc
                        if len(desc) > 300:
                            desc = desc[:300]
                charts.append({
                    "bbox": bbox,
                    "y": y0,
                    "description": desc
                })

        # Optionally, vector-only charts heuristic
        if not charts and drawings_count > 30:
            charts.append({
                "bbox": (0.0, 0.0, 0.0, 0.0),
                "y": 9e9,
                "description": "Detected vector-based chart (heuristic)"
            })

        return charts