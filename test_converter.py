from pathlib import Path
import pytest
import pymupdf
from docx import Document
from converter import convert_pdf_to_word, ConversionError

@pytest.fixture
def pdf(tmp_path):
    path = tmp_path / 'sample.pdf'
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), 'Hello PDF Precision', fontsize=12)
    doc.save(path)
    doc.close()
    return path

def test_convert_text_and_keep_original(pdf, tmp_path):
    before = pdf.read_bytes()
    result = convert_pdf_to_word(pdf, tmp_path / 'editable.docx')
    assert result.pages == 1 and result.text_pages == 1
    assert 'Hello PDF Precision' in '\n'.join(p.text for p in Document(result.output).paragraphs)
    assert pdf.read_bytes() == before

def test_no_overwrite(pdf, tmp_path):
    out = tmp_path / 'existing.docx'
    out.write_bytes(b'original')
    with pytest.raises(ConversionError):
        convert_pdf_to_word(pdf, out)
    assert out.read_bytes() == b'original'

def test_scanned_page_rejected(tmp_path):
    src = tmp_path / 'blank.pdf'
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(src)
    pdf.close()
    with pytest.raises(ConversionError, match='OCR'):
        convert_pdf_to_word(src, tmp_path / 'blank.docx')
    assert not (tmp_path / 'blank.docx').exists()

def test_invalid_source(tmp_path):
    with pytest.raises(ConversionError):
        convert_pdf_to_word(tmp_path / 'missing.pdf', tmp_path / 'out.docx')

def test_multipage(pdf, tmp_path):
    with pymupdf.open(pdf) as d:
        page = d.new_page()
        page.insert_text((72, 72), 'Second page')
        second = tmp_path / 'two.pdf'
        d.save(second)
    result = convert_pdf_to_word(second, tmp_path / 'two.docx')
    assert result.pages == 2 and result.text_pages == 2
    text = '\n'.join(p.text for p in Document(result.output).paragraphs)
    assert 'Second page' in text
