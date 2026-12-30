"""PDF Precision Hybrid: PDF to editable Word, independent implementation.

Digital-text MVP. Scanned pages are flagged rather than silently discarded.
Does not edit source PDFs or import SameSamePDF.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import re
import os
import tempfile

import pymupdf
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

class ConversionError(Exception):
    pass

@dataclass
class ConversionReport:
    output: Path
    pages: int
    text_pages: int
    image_only_pages: list[int]
    paragraphs: int
    warnings: list[str]

RTL = re.compile(r'[\u0590-\u05ff\u0600-\u06ff]')

def set_rtl(paragraph):
    ppr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), '1')
    ppr.append(bidi)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT

def _spans_to_paragraph(doc, line):
    spans = [s for s in line.get('spans', []) if s.get('text', '').strip()]
    if not spans:
        return 0
    paragraph = doc.add_paragraph()
    text = ''.join(s.get('text', '') for s in spans)
    if RTL.search(text):
        set_rtl(paragraph)
    for span in spans:
        run = paragraph.add_run(span.get('text', ''))
        font = span.get('font', '')
        if font:
            run.font.name = font
        size = span.get('size', 11)
        if isinstance(size, (int, float)) and 4 <= size <= 72:
            run.font.size = Pt(size)
        run.bold = bool(span.get('flags', 0) & 16)
        run.italic = bool(span.get('flags', 0) & 2)
    return 1

def convert_pdf_to_word(source, destination, *, refuse_scanned=True) -> ConversionReport:
    src, dst = Path(source).resolve(), Path(destination).resolve()
    if not src.is_file() or src.suffix.lower() != '.pdf':
        raise ConversionError('Select an existing PDF.')
    if dst.suffix.lower() != '.docx' or dst == src:
        raise ConversionError('Destination must be a separate .docx file.')
    if dst.exists():
        raise ConversionError('Destination exists; choose another name to avoid overwriting.')
    if not dst.parent.is_dir():
        raise ConversionError('Destination directory does not exist.')

    document = Document()
    paragraphs = 0
    text_pages = 0
    image_only = []
    warnings = ['Layout, images and editable tables are not yet reconstructed in this MVP.']
    try:
        with pymupdf.open(src) as pdf:
            if pdf.needs_pass:
                raise ConversionError('Password-protected PDFs are not supported.')
            pages = len(pdf)
            if pages == 0:
                raise ConversionError('PDF has no pages.')
            # Preflight before writing output.
            for index, page in enumerate(pdf):
                if not page.get_text('text').strip():
                    image_only.append(index + 1)
            if image_only and refuse_scanned:
                raise ConversionError('No extractable text on pages: ' + ', '.join(map(str, image_only)) + '. OCR is not implemented yet.')
            for index, page in enumerate(pdf):
                if index:
                    document.add_page_break()
                blocks = page.get_text('dict').get('blocks', [])
                page_paras = 0
                for block in sorted(blocks, key=lambda b: (round(b['bbox'][1] / 8), b['bbox'][0])):
                    if block.get('type') != 0:
                        continue
                    for line in block.get('lines', []):
                        page_paras += _spans_to_paragraph(document, line)
                paragraphs += page_paras
                if page_paras:
                    text_pages += 1
        fd, tmp = tempfile.mkstemp(prefix='.pdfprecision_', suffix='.docx', dir=dst.parent)
        os.close(fd)
        try:
            document.save(tmp)
            check = Document(tmp)
            if not check.paragraphs:
                raise ConversionError('Output validation failed: no paragraphs.')
            if dst.exists():
                raise ConversionError('Output path became occupied; not overwriting.')
            os.replace(tmp, dst)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
    except ConversionError:
        raise
    except Exception as exc:
        raise ConversionError(f'Conversion failed: {exc}') from exc
    if image_only:
        warnings.append('Pages without extractable text: ' + ', '.join(map(str, image_only)))
    return ConversionReport(dst, pages, text_pages, image_only, paragraphs, warnings)
