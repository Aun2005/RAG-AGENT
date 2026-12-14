
import os
import shutil

import pymupdf
import pytesseract

from PIL import Image


# Tesseract executable configuration
TESSERACT_PATH = os.getenv("TESSERACT_CMD")

if TESSERACT_PATH:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH
else:
    detected_path = shutil.which("tesseract")

    if detected_path:
        pytesseract.pytesseract.tesseract_cmd = detected_path


def load_pdf(file_path):

    doc = pymupdf.open(file_path)

    extracted_pages = []

    try:
        for page_number, page in enumerate(doc, start=1):

            # First try normal PDF text extraction
            text = page.get_text().strip()

            # Use OCR when the page contains very little text
            if len(text) < 100:

                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2),
                    alpha=False
                )

                image = Image.frombytes(
                    "RGB",
                    [pix.width, pix.height],
                    pix.samples
                )

                text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                ).strip()

            extracted_pages.append(
                f"\n--- Page {page_number} ---\n{text}"
            )

    finally:
        doc.close()

    return "\n".join(extracted_pages)
