"""
Example usage of the OCR PDF Parser library
"""

from assemble import JSONAssembler
import logging

# Configure logging to see progress
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


def example_basic_usage():
    """Basic usage - parse a PDF with default settings"""
    assembler = JSONAssembler()
    doc = assembler.parse("input.pdf")
    assembler.write_json(doc, "output.json")
    print("Basic parsing complete!")


def example_with_ocr():
    """Parse with OCR enabled for chart descriptions"""
    assembler = JSONAssembler(use_ocr=True)
    doc = assembler.parse("input.pdf")
    assembler.write_json(doc, "output_with_ocr.json")
    print("Parsing with OCR complete!")


def example_custom_table_engine():
    """Use specific table extraction engine"""
    assembler = JSONAssembler(table_engine="pdfplumber")
    doc = assembler.parse("input.pdf")
    assembler.write_json(doc, "output_pdfplumber.json")
    print("Parsing with PDFPlumber complete!")


def example_limited_pages():
    """Process only first 5 pages"""
    assembler = JSONAssembler(max_pages=5)
    doc = assembler.parse("input.pdf")
    assembler.write_json(doc, "output_5_pages.json")
    print("Limited page parsing complete!")


def example_custom_headings():
    """Override automatic heading detection"""
    heading_overrides = {
        "body": 11.0,
        "h1": 16.0,
        "h2": 14.0
    }
    assembler = JSONAssembler(heading_overrides=heading_overrides)
    doc = assembler.parse("input.pdf")
    assembler.write_json(doc, "output_custom_headers.json")
    print("Parsing with custom headings complete!")


def example_programmatic_access():
    """Access parsed data programmatically"""
    assembler = JSONAssembler()
    doc = assembler.parse("input.pdf")
    
    # Iterate through pages
    for page in doc.pages:
        print(f"\n=== Page {page.page_number} ===")
        
        # Iterate through content blocks
        for block in page.content:
            if block.type == "paragraph":
                print(f"[Paragraph] {block.text[:50]}...")
                print(f"  Section: {block.section}, Subsection: {block.sub_section}")
            
            elif block.type == "table":
                print(f"[Table] {len(block.table_data)} rows x {len(block.table_data[0]) if block.table_data else 0} cols")
                print(f"  Section: {block.section}, Subsection: {block.sub_section}")
            
            elif block.type == "chart":
                print(f"[Chart] {block.description}")
                print(f"  Section: {block.section}, Subsection: {block.sub_section}")


def example_full_featured():
    """Use all features together"""
    assembler = JSONAssembler(
        use_ocr=True,
        table_engine="auto",
        max_pages=None,  # Process all pages
        heading_overrides=None  # Auto-detect headings
    )
    
    doc = assembler.parse("input.pdf")
    
    # Save to JSON
    assembler.write_json(doc, "output_full.json")
    
    # Print summary
    total_paragraphs = 0
    total_tables = 0
    total_charts = 0
    
    for page in doc.pages:
        for block in page.content:
            if block.type == "paragraph":
                total_paragraphs += 1
            elif block.type == "table":
                total_tables += 1
            elif block.type == "chart":
                total_charts += 1
    
    print(f"\n=== Summary ===")
    print(f"Total Pages: {len(doc.pages)}")
    print(f"Paragraphs: {total_paragraphs}")
    print(f"Tables: {total_tables}")
    print(f"Charts: {total_charts}")


if __name__ == "__main__":
    # Uncomment the example you want to run
    
    # example_basic_usage()
    # example_with_ocr()
    # example_custom_table_engine()
    # example_limited_pages()
    # example_custom_headings()
    # example_programmatic_access()
    example_full_featured()
