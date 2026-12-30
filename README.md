# PDF Precision Hybrid - PDF to Word MVP

This is an independent, testable **starter implementation**, not a merge into the existing GitHub project. No SameSamePDF code or executable is used.

## Scope
- Digital PDF to editable DOCX text with basic font-size, bold/italic and RTL paragraph direction.
- The source PDF is never modified. Existing DOCX outputs are never overwritten.
- Scanned/image-only pages are rejected with an explicit OCR warning.
- Images, layout fidelity, editable tables/merged cells and OneNote are not yet implemented.

## Setup on Windows
Run from the folder containing `main.py`:

```powershell
python -m pip install -r requirements.txt
python main.py
```

## Tests
```powershell
python -m pip install pytest
python -m pytest -q test_converter.py
```

## Git integration
Review the contents and merge on a new branch. **Do not replace your repository's existing `main.py` blindly**; it is provided as a standalone example entrypoint. Compare with your current application first. Suggested folder: `prototype/pdf_to_word/`.

## Roadmap
1. Integrate with actual application UI after obtaining its source.
2. Document intermediate representation with coordinates and reading order.
3. OCR for Hebrew/English scanned pages.
4. Editable table reconstruction with merged cells.
5. Visual validation against rendered Word output.
6. Optional OneNote export.
