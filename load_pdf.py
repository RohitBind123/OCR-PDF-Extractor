from typing import Iterator, Optional, Tuple
import fitz  # PyMuPDF
import pdfplumber


class PDFLoader:
    """
    Opens a PDF once, provides paired PyMuPDF and pdfplumber pages.
    Usage:
        with PDFLoader(path) as loader:
            for i, (fz, pl) in loader.iter_pages():
                ...
    """
    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self._fz_doc: Optional[fitz.Document] = None
        self._pl_doc: Optional[pdfplumber.pdf.PDF] = None

    def __enter__(self):
        self._fz_doc = fitz.open(self.pdf_path)
        self._pl_doc = pdfplumber.open(self.pdf_path)
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._fz_doc:
            self._fz_doc.close()
        if self._pl_doc:
            self._pl_doc.close()

    @property
    def fz(self) -> fitz.Document:
        if not self._fz_doc:
            raise RuntimeError("PDFLoader not opened. Use with-context.")
        return self._fz_doc

    @property
    def pl(self) -> pdfplumber.pdf.PDF:
        if not self._pl_doc:
            raise RuntimeError("PDFLoader not opened. Use with-context.")
        return self._pl_doc

    @property
    def page_count(self) -> int:
        return len(self.fz)

    def iter_pages(self, max_pages: Optional[int] = None) -> Iterator[Tuple[int, fitz.Page, pdfplumber.page.Page]]:
        n = self.page_count if max_pages is None else min(self.page_count, max_pages)
        for i in range(n):
            yield i, self.fz.load_page(i), self.pl.pages[i]