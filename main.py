import argparse
import logging
from assemble import JSONAssembler


def build_parser():
    p = argparse.ArgumentParser(description="Parse a PDF into structured JSON (paragraphs, tables, charts).")
    p.add_argument("input_pdf", help="Path to input PDF file")
    p.add_argument("-o", "--output", default="output.json", help="Path to output JSON")
    p.add_argument("--ocr", action="store_true", help="Use OCR for chart descriptions (requires Tesseract)")
    p.add_argument("--table-engine", default="auto", choices=["auto", "camelot", "pdfplumber"],
                   help="Table extraction engine")
    p.add_argument("--max-pages", type=int, default=None, help="Limit number of pages to process")
    p.add_argument("--loglevel", default="INFO", help="Logging level (DEBUG, INFO, WARNING, ERROR)")
    # Optional manual overrides for heading thresholds
    p.add_argument("--h1-size", type=float, default=None, help="Override detected H1 font size")
    p.add_argument("--h2-size", type=float, default=None, help="Override detected H2 font size")
    p.add_argument("--body-size", type=float, default=None, help="Override detected body font size")
    return p


def main():
    args = build_parser().parse_args()
    logging.basicConfig(level=getattr(logging, args.loglevel.upper(), logging.INFO),
                        format="%(levelname)s %(message)s")

    heading_overrides = {}
    if args.h1_size is not None:
        heading_overrides["h1"] = args.h1_size
    if args.h2_size is not None:
        heading_overrides["h2"] = args.h2_size
    if args.body_size is not None:
        heading_overrides["body"] = args.body_size

    assembler = JSONAssembler(
        use_ocr=args.ocr,
        table_engine=args.table_engine,
        max_pages=args.max_pages,
        heading_overrides=heading_overrides or None,
    )

    doc = assembler.parse(args.input_pdf)
    assembler.write_json(doc, args.output)
    logging.info(f"Wrote JSON to {args.output}")


if __name__ == "__main__":
    main()