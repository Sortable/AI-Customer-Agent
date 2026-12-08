from pathlib import Path
from pypdf import PdfReader


def doctrang(tep):
    for trang, dulieu in enumerate(PdfReader(tep).pages, start=1):
        vanban = " ".join((dulieu.extract_text() or "").split())
        if vanban:
            yield trang, vanban


if __name__ == "__main__":
    tep = Path(__file__).resolve().parents[1] / "data" / "tailieu" / "hanhly.pdf"
    for trang, vanban in doctrang(tep):
        print(f"\nTrang {trang} | {len(vanban)} ký tự")
        print(vanban[:300])