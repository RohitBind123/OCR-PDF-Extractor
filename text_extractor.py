from typing import List, Dict, Any, Tuple
from common import normalize_whitespace, dehyphenate, rects_intersect
from section_detector import SectionHeaderDetector

Rect = Tuple[float, float, float, float]


class TextExtractor:
    """
    Extracts:
      - heading markers (H1/H2) with y-position
      - paragraph blocks (without section metadata) with y-position
    Skips text that lies inside provided exclusion boxes (tables, charts).
    """
    def __init__(self, detector: SectionHeaderDetector):
        self.detector = detector

    def extract(self, fz_page, exclude_boxes: List[Rect]) -> Dict[str, Any]:
        page_dict = fz_page.get_text("dict")
        headings: List[Dict[str, Any]] = []  # {kind: 'H1'|'H2', 'text', 'y'}
        paragraphs: List[Dict[str, Any]] = []  # {type: 'paragraph', 'text', 'y'}

        def intersects_any(rect: Rect) -> bool:
            return any(rects_intersect(rect, b) for b in exclude_boxes)

        for block in page_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            block_bbox = tuple(block.get("bbox", (0, 0, 0, 0)))
            if intersects_any(block_bbox):  # within tables/charts
                continue

            # Collect nonempty lines
            lines_info = []
            for ln in block.get("lines", []):
                spans = ln.get("spans", [])
                text = normalize_whitespace("".join(s.get("text", "") for s in spans))
                if text:
                    lines_info.append((tuple(ln.get("bbox", (0, 0, 0, 0))), spans, text))

            if not lines_info:
                continue

            current_paragraph_lines = []
            for line_bbox, line_spans, line_text in lines_info:
                cls = self.detector.classify_line(line_spans)

                if cls in ("H1", "H2"):
                    # If there's an accumulated paragraph, save it first
                    if current_paragraph_lines:
                        text = dehyphenate(current_paragraph_lines)
                        if text.strip():
                            paragraphs.append({
                                "kind": "paragraph",
                                "text": text,
                                "y": current_paragraph_lines[0][0][1] # Use y of first line in paragraph
                            })
                        current_paragraph_lines = []
                    headings.append({"kind": cls, "text": line_text, "y": line_bbox[1]})
                else: # Body text
                    current_paragraph_lines.append((line_bbox, line_spans, line_text))
            
            # Save any remaining accumulated paragraph
            if current_paragraph_lines:
                text = dehyphenate(current_paragraph_lines)
                if text.strip():
                    paragraphs.append({
                        "kind": "paragraph",
                        "text": text,
                        "y": current_paragraph_lines[0][0][1] # Use y of first line in paragraph
                    })

        return {"headings": headings, "paragraphs": paragraphs}