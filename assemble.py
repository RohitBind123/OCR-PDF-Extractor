from typing import Optional, List, Dict, Any
import json
import logging

from models import Document, Page, ParagraphBlock, TableBlock, ChartBlock
from load_pdf import PDFLoader
from section_detector import SectionHeaderDetector
from text_extractor import TextExtractor
from table_extractor import TableExtractor
from chart_extractor import ChartExtractor
from common import rects_intersect


class JSONAssembler:
    """
    Orchestrates the full pipeline:
      - thresholds for headings
      - per-page: tables, charts, text + headings
      - sort in reading order
      - assign section/sub_section context
      - validate with Pydantic and write JSON
    """
    def __init__(
        self,
        use_ocr: bool = False,
        table_engine: str = "auto",
        max_pages: Optional[int] = None,
        heading_overrides: Optional[dict] = None,
    ):
        self.use_ocr = use_ocr
        self.table_engine = table_engine
        self.max_pages = max_pages
        self.heading_overrides = heading_overrides or {}

    def parse(self, pdf_path: str) -> Document:
        with PDFLoader(pdf_path) as loader:
            # Compute thresholds (with optional overrides)
            auto = SectionHeaderDetector.compute_thresholds(loader.fz)
            thresholds = {
                "body": self.heading_overrides.get("body", auto["body"]),
                "h1": self.heading_overrides.get("h1", auto["h1"]),
                "h2": self.heading_overrides.get("h2", auto["h2"]),
            }
            logging.info(f"Heading thresholds: {thresholds}")

            detector = SectionHeaderDetector(thresholds)
            text_extractor = TextExtractor(detector)
            table_extractor = TableExtractor(engine=self.table_engine)
            chart_extractor = ChartExtractor(use_ocr=self.use_ocr)

            pages: List[Page] = []
            current_section: Optional[str] = None
            current_sub: Optional[str] = None

            for i, fz_page, pl_page in loader.iter_pages(max_pages=self.max_pages):
                page_num = i + 1
                logging.info(f"Processing page {page_num}")

                # 1) Tables
                tables_raw = table_extractor.extract(pdf_path, page_num, pl_page)
                table_boxes = [tuple(t["bbox"]) for t in tables_raw]

                # 2) Charts
                charts_raw = chart_extractor.extract(fz_page)
                chart_boxes = [tuple(c["bbox"]) for c in charts_raw if c.get("bbox")]

                # 3) Text (paragraphs + headings), skipping table/chart regions
                exclude_boxes = table_boxes
                text = text_extractor.extract(fz_page, exclude_boxes)

                # 4) Merge into a reading-ordered stream with y-coordinates
                raw_items: List[Dict[str, Any]] = []

                # Headings (markers only)
                for h in text["headings"]:
                    raw_items.append({"kind": h["kind"], "y": h["y"], "text": h["text"]})

                # Paragraphs
                for p in text["paragraphs"]:
                    raw_items.append({"kind": "paragraph", "y": p["y"], "text": p["text"]})

                # Tables
                for t in tables_raw:
                    raw_items.append({
                        "kind": "table",
                        "y": t["bbox"][1],
                        "table_data": t["table_data"],
                        "description": None
                    })

                # Charts
                for c in charts_raw:
                    raw_items.append({
                        "kind": "chart",
                        "y": c["y"],
                        "description": c.get("description")
                    })

                raw_items.sort(key=lambda it: it["y"])

                # 5) Assign section/sub_section context while iterating in order
                page_blocks = []
                for it in raw_items:
                    kind = it["kind"]
                    if kind == "H1":
                        current_section = it["text"]
                        current_sub = None
                    elif kind == "H2":
                        current_sub = it["text"]
                    elif kind == "paragraph":
                        page_blocks.append(ParagraphBlock(
                            text=it["text"],
                            section=current_section,
                            sub_section=current_sub
                        ))
                    elif kind == "table":
                        page_blocks.append(TableBlock(
                            table_data=it["table_data"],
                            description=it.get("description"),
                            section=current_section,
                            sub_section=current_sub
                        ))
                    elif kind == "chart":
                        page_blocks.append(ChartBlock(
                            description=it.get("description"),
                            data_points=None,
                            section=current_section,
                            sub_section=current_sub
                        ))

                pages.append(Page(page_number=page_num, content=page_blocks))

            doc = Document(pages=pages)
            return doc

    @staticmethod
    def write_json(doc: Document, out_path: str):
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(doc.model_dump_json(indent=2))