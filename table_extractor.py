from typing import List, Dict, Any, Optional, Tuple
import logging
from common import normalize_whitespace

Rect = Tuple[float, float, float, float]

# Optional Camelot import (preferred for table content if available)
try:
    import camelot  # type: ignore
    HAS_CAMELOT = True
except Exception:
    HAS_CAMELOT = False


class TableExtractor:
    """
    Extracts tables as list-of-lists with their bounding boxes.
    Strategy:
      - Detect table boxes with pdfplumber (reliable for geometry)
      - For content: try Camelot (if installed) else fall back to pdfplumber's extract()
    """
    def __init__(self, engine: str = "auto"):
        engine = engine.lower()
        if engine not in ("auto", "camelot", "pdfplumber"):
            engine = "auto"
        self.engine = engine

    def _clean_grid(self, data):
        cleaned = []
        for row in data or []:
            cleaned.append([normalize_whitespace((str(c) if c is not None else "")) for c in row])
        return cleaned

    def extract(self, pdf_path: str, page_number_1based: int, pl_page) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []

        # Step 1: detect bounding boxes with pdfplumber
        try:
            pl_tables = pl_page.find_tables()
        except Exception as e:
            logging.debug(f"pdfplumber find_tables failed on page {page_number_1based}: {e}")
            pl_tables = []

        bboxes: List[Rect] = []
        plumber_data: List[List[List[str]]] = []
        for t in pl_tables:
            bboxes.append(tuple(t.bbox))  # (x0, top, x1, bottom)
            try:
                plumber_data.append(self._clean_grid(t.extract()))
            except Exception:
                plumber_data.append([])

        # Step 2: try Camelot for content
        cam_data: List[List[List[str]]] = []
        used_camelot = False
        if (self.engine in ("auto", "camelot")) and HAS_CAMELOT:
            try:
                # Try lattice first, then stream
                tables_lat = camelot.read_pdf(pdf_path, pages=str(page_number_1based), flavor="lattice")
                tables = tables_lat
                if len(tables) == 0:
                    tables_str = camelot.read_pdf(pdf_path, pages=str(page_number_1based), flavor="stream")
                    tables = tables_str
                for t in tables:
                    df = t.df  # pandas DataFrame
                    cam_data.append(self._clean_grid(df.values.tolist()))
                used_camelot = len(cam_data) > 0
            except Exception as e:
                logging.debug(f"Camelot extraction failed on page {page_number_1based}: {e}")

        # Step 3: assemble results pairing geometries with content
        # Prefer Camelot content if available; otherwise use pdfplumber content
        n = max(len(bboxes), len(cam_data), len(plumber_data))
        for i in range(n):
            bbox = bboxes[i] if i < len(bboxes) else (0.0, 0.0, 0.0, 0.0)
            if used_camelot and i < len(cam_data):
                data = cam_data[i]
            elif i < len(plumber_data):
                data = plumber_data[i]
            else:
                data = []
            results.append({
                "bbox": bbox,
                "table_data": data
            })

        return results