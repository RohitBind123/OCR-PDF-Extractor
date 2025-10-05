# Contributing to PDF to Structured JSON Parser

Thank you for considering contributing to this project! We welcome contributions from everyone.

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue on GitHub with:
- A clear, descriptive title
- Steps to reproduce the issue
- Expected behavior vs. actual behavior
- Your environment (OS, Python version, etc.)
- Sample PDF (if possible) or description of the PDF structure

### Suggesting Enhancements

We love new ideas! Please open an issue with:
- Clear description of the enhancement
- Why this would be useful
- Any implementation ideas you have

### Pull Requests

1. **Fork the repository** and create your branch from `main`
2. **Set up your environment**:
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Make your changes**:
   - Write clear, commented code
   - Follow PEP 8 style guidelines
   - Add docstrings to functions and classes
   - Update documentation if needed

4. **Test your changes**:
   - Test with various PDF types
   - Ensure existing functionality isn't broken
   - Add new test cases if applicable

5. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Brief description of your changes"
   ```

6. **Push to your fork**:
   ```bash
   git push origin your-branch-name
   ```

7. **Open a Pull Request** with:
   - Clear title and description
   - Reference to related issues
   - Screenshots or examples if applicable

## Development Guidelines

### Code Style

- Follow PEP 8
- Use meaningful variable names
- Keep functions focused and concise
- Add type hints where possible
- Document complex logic

### Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- First line should be 50 characters or less
- Add detailed description if needed

### Areas for Contribution

- **Performance**: Optimize processing speed for large PDFs
- **Accuracy**: Improve table, chart, and section detection
- **Features**: Add new extraction capabilities
- **Documentation**: Improve README, add tutorials
- **Tests**: Add unit tests and integration tests
- **Bug Fixes**: Fix reported issues

## Project Structure

```
ocr_pdf/
├── main.py                # CLI entry point
├── assemble.py           # Main orchestration
├── models.py             # Data models
├── load_pdf.py           # PDF loading
├── text_extractor.py     # Text extraction
├── table_extractor.py    # Table extraction
├── chart_extractor.py    # Chart detection
├── section_detector.py   # Header detection
└── common.py            # Utilities
```

## Questions?

Feel free to open an issue with your question or reach out to the maintainers.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Help maintain a positive community

Thank you for contributing! 🎉
