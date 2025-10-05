# Quick Start Guide

Get started with the PDF to Structured JSON Parser in minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ocr_pdf.git
cd ocr_pdf

# Create virtual environment
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Your First PDF Parse

### 1. Basic Command Line Usage

```bash
python main.py your_document.pdf
```

This will create `output.json` with all extracted content.

### 2. View the Output

```bash
cat output.json  # On Windows: type output.json
```

You'll see structured content like:
```json
{
  "pages": [
    {
      "page_number": 1,
      "content": [
        {
          "type": "paragraph",
          "text": "Your extracted text...",
          "section": "Introduction",
          "sub_section": null
        }
      ]
    }
  ]
}
```

### 3. With Custom Output

```bash
python main.py your_document.pdf -o my_output.json
```

### 4. Enable OCR for Charts

```bash
# First install Tesseract OCR
# Ubuntu: sudo apt-get install tesseract-ocr
# macOS: brew install tesseract
# Windows: Download from GitHub

python main.py your_document.pdf --ocr
```

### 5. Process Only First 5 Pages

```bash
python main.py large_document.pdf --max-pages 5
```

## Programmatic Usage

Create a Python script:

```python
from assemble import JSONAssembler

# Create assembler
assembler = JSONAssembler()

# Parse PDF
doc = assembler.parse("your_document.pdf")

# Access data
for page in doc.pages:
    print(f"Page {page.page_number}")
    for block in page.content:
        if block.type == "paragraph":
            print(f"Text: {block.text[:100]}...")
        elif block.type == "table":
            print(f"Table with {len(block.table_data)} rows")

# Save to JSON
assembler.write_json(doc, "output.json")
```

## Common Use Cases

### Extract Tables Only

```python
from assemble import JSONAssembler

assembler = JSONAssembler(table_engine="pdfplumber")
doc = assembler.parse("tables.pdf")

for page in doc.pages:
    for block in page.content:
        if block.type == "table":
            print(f"Found table on page {page.page_number}")
            print(block.table_data)
```

### Find All Charts

```python
from assemble import JSONAssembler

assembler = JSONAssembler(use_ocr=True)
doc = assembler.parse("charts.pdf")

for page in doc.pages:
    for block in page.content:
        if block.type == "chart":
            print(f"Chart: {block.description}")
```

### Extract Specific Sections

```python
from assemble import JSONAssembler

assembler = JSONAssembler()
doc = assembler.parse("report.pdf")

for page in doc.pages:
    for block in page.content:
        if block.section == "Financial Analysis":
            print(f"Content from Financial Analysis section")
            print(block)
```

## Troubleshooting

### Issue: No output generated
**Solution**: Check logs with `--loglevel DEBUG`

### Issue: Tables not detected
**Solution**: Try different engine: `--table-engine pdfplumber`

### Issue: Wrong sections detected
**Solution**: Manually set thresholds: `--h1-size 16 --h2-size 14`

### Issue: Out of memory
**Solution**: Process in batches: `--max-pages 10`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [example.py](example.py) for more code examples
- Explore the source code to understand the internals
- Contribute improvements via pull requests!

## Need Help?

- Open an issue on GitHub
- Check existing issues for solutions
- Review the documentation

Happy parsing! 🎉
