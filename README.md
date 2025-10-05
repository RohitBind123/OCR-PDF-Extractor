# PDF to Structured JSON Parser

A robust Python-based PDF parsing tool that extracts structured content from PDF documents, including text paragraphs, tables, and charts, with intelligent section detection and hierarchical organization.

## 🌟 Features

- **Multi-Element Extraction**: Extracts paragraphs, tables, and charts from PDF documents
- **Section Detection**: Automatically detects and assigns hierarchical section headers (H1, H2)
- **Table Parsing**: Supports multiple table extraction engines (Camelot, PDFPlumber, auto-detection)
- **Chart Detection**: Identifies charts and figures with optional OCR-based descriptions
- **Reading Order**: Maintains proper content flow by sorting elements in reading order
- **Structured Output**: Generates clean, validated JSON output using Pydantic models
- **Flexible Configuration**: Customizable heading thresholds and processing options
- **OCR Support**: Optional OCR integration for chart text extraction (Tesseract)

## 📋 Requirements

- Python 3.7+
- Tesseract OCR (optional, for chart descriptions)

## 🚀 Installation

1. **Clone the repository**
```bash
git clone <your-repository-url>
cd ocr_pdf
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv env
source env/bin/activate  # On Windows: env\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install Tesseract OCR** (optional, for chart OCR)
   - **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`
   - **Windows**: Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)

## 💻 Usage

### Basic Usage

```bash
python main.py input.pdf
```

This will generate `output.json` with structured content from the PDF.

### Advanced Options

```bash
python main.py input.pdf -o custom_output.json \
  --ocr \
  --table-engine camelot \
  --max-pages 10 \
  --loglevel DEBUG
```

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `input_pdf` | Path to input PDF file | Required |
| `-o, --output` | Path to output JSON file | `output.json` |
| `--ocr` | Enable OCR for chart descriptions | `False` |
| `--table-engine` | Table extraction engine: `auto`, `camelot`, or `pdfplumber` | `auto` |
| `--max-pages` | Limit number of pages to process | All pages |
| `--loglevel` | Logging level: DEBUG, INFO, WARNING, ERROR | `INFO` |
| `--h1-size` | Override H1 heading font size detection | Auto-detect |
| `--h2-size` | Override H2 heading font size detection | Auto-detect |
| `--body-size` | Override body text font size detection | Auto-detect |

## 📊 Output Format

The tool generates a JSON file with the following structure:

```json
{
  "pages": [
    {
      "page_number": 1,
      "content": [
        {
          "type": "paragraph",
          "text": "Sample paragraph text...",
          "section": "Introduction",
          "sub_section": null
        },
        {
          "type": "table",
          "table_data": [
            ["Header 1", "Header 2"],
            ["Row 1 Col 1", "Row 1 Col 2"]
          ],
          "description": null,
          "section": "Data Analysis",
          "sub_section": "Results"
        },
        {
          "type": "chart",
          "description": "Figure 1: Revenue Growth Chart",
          "data_points": null,
          "section": "Financial Overview",
          "sub_section": null
        }
      ]
    }
  ]
}
```

### Content Block Types

1. **Paragraph Block**
   - `type`: "paragraph"
   - `text`: Extracted paragraph text
   - `section`: Current H1 section header
   - `sub_section`: Current H2 subsection header

2. **Table Block**
   - `type`: "table"
   - `table_data`: 2D array of table cells
   - `description`: Optional table caption
   - `section`: Current H1 section header
   - `sub_section`: Current H2 subsection header

3. **Chart Block**
   - `type`: "chart"
   - `description`: Chart caption or OCR-extracted text
   - `data_points`: Reserved for future data extraction
   - `section`: Current H1 section header
   - `sub_section`: Current H2 subsection header

## 🏗️ Architecture

### Project Structure

```
ocr_pdf/
├── main.py                 # CLI entry point
├── assemble.py            # Main orchestration logic
├── models.py              # Pydantic data models
├── load_pdf.py            # PDF loading utilities
├── text_extractor.py      # Text and paragraph extraction
├── table_extractor.py     # Table detection and extraction
├── chart_extractor.py     # Chart detection and OCR
├── section_detector.py    # Section header detection
├── common.py              # Shared utilities
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

### Processing Pipeline

1. **PDF Loading**: Opens PDF with PyMuPDF (fitz) and PDFPlumber
2. **Threshold Detection**: Automatically detects font sizes for headers
3. **Page-by-Page Processing**:
   - Extract tables (using Camelot or PDFPlumber)
   - Detect charts (image blocks with captions)
   - Extract text paragraphs (excluding table/chart regions)
   - Identify section headers (H1, H2)
4. **Content Sorting**: Arrange all elements in reading order (top to bottom)
5. **Context Assignment**: Associate each element with current section/subsection
6. **Validation**: Validate structure with Pydantic models
7. **Output**: Write formatted JSON file

## 🔧 Customization

### Manual Heading Thresholds

If automatic header detection doesn't work well for your PDF:

```bash
python main.py input.pdf --h1-size 16.0 --h2-size 14.0 --body-size 11.0
```

### Table Engine Selection

- **auto**: Tries Camelot first, falls back to PDFPlumber
- **camelot**: Better for PDFs with clear table grids
- **pdfplumber**: Better for complex or borderless tables

```bash
python main.py input.pdf --table-engine pdfplumber
```

## 🐛 Troubleshooting

### Common Issues

**1. "Tesseract not found" error**
   - Install Tesseract OCR or run without `--ocr` flag

**2. Empty tables extracted**
   - Try switching table engine: `--table-engine pdfplumber`

**3. Headers not detected correctly**
   - Use manual thresholds: `--h1-size X --h2-size Y`
   - Check logs with `--loglevel DEBUG`

**4. Memory issues with large PDFs**
   - Process in batches: `--max-pages 50`

## 📝 Dependencies

- **PyMuPDF (fitz)**: PDF rendering and text extraction
- **pdfplumber**: Alternative PDF parsing and table extraction
- **pdfminer.six**: Low-level PDF text extraction
- **Pillow**: Image processing
- **pytesseract**: OCR integration (optional)
- **pydantic**: Data validation and serialization

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- Built with PyMuPDF, PDFPlumber, and Camelot
- OCR powered by Tesseract
- Data validation with Pydantic

## 📧 Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

**Note**: This tool works best with well-formatted PDF documents. Scanned PDFs or PDFs with complex layouts may require OCR or additional processing steps.
