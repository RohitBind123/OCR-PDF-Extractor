from typing import Dict, List, Any
import statistics
import logging
from common import is_bold_font


class SectionHeaderDetector:
    """
    Determines heading thresholds (body/h1/h2) from document fonts and
    classifies text lines as H1/H2/Body using font size + boldness heuristics.
    """
    def __init__(self, thresholds: Dict[str, float]):
        self.thresholds = thresholds

    @staticmethod
    def compute_thresholds(fz_doc) -> Dict[str, float]:
        sizes: List[float] = []
        for page in fz_doc:
            d = page.get_text("dict")
            for block in d.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        t = span.get("text", "").strip()
                        if t:
                            try:
                                sizes.append(round(float(span.get("size", 0.0)), 1))
                            except Exception:
                                pass
        if not sizes:
            return {"body": 10.0, "h1": 14.0, "h2": 12.0}

        try:
            body = statistics.mode(sizes)
        except statistics.StatisticsError:
            body = statistics.median(sizes)

        uniq = sorted(set(sizes), reverse=True)
        candidates = [s for s in uniq if s > body + 0.4]
        if len(candidates) >= 2:
            h1, h2 = candidates[0], candidates[1]
        elif len(candidates) == 1:
            h1, h2 = candidates[0], max(body + 1.0, body + 0.5)
        else:
            h1, h2 = body + 2.0, body + 1.0

        return {"body": float(body), "h1": float(h1), "h2": float(h2)}

    def classify_line(self, spans: List[dict]) -> str:
        """Return 'H1', 'H2', or 'Body'."""
        if not spans:
            return "Body"
        max_size = max(float(s.get("size", 0.0)) for s in spans)
        any_bold = any(is_bold_font(s.get("font", "")) for s in spans)
        text = "".join(s.get("text", "") for s in spans).strip()
        logging.debug(f"Classifying: text='{text}', max_size={max_size}, any_bold={any_bold}, thresholds={self.thresholds}")

        if max_size >= self.thresholds["h1"] - 0.1:
            logging.debug(f"  -> Classified as H1")
            return "H1"
        if max_size >= self.thresholds["h2"] - 0.1 or (any_bold and max_size >= self.thresholds["body"]):
            logging.debug(f"  -> Classified as H2")
            return "H2"
        logging.debug(f"  -> Classified as Body")
        return "Body"