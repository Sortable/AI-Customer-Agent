from pathlib import Path
from xuly.docpdf import doctrang


def chiadoan(tep, nguon):
    for trang, vanban in doctrang(tep):
        tu = vanban.split()
        dau = 0
        while dau < len(tu):
            cuoi = min(dau + 100, len(tu))
            yield {
                "tep": tep.name,
                "trang": trang,
                "nguon": nguon,
                "noidung": " ".join(tu[dau:cuoi]),
            }
            if cuoi == len(tu):
                break
            dau = cuoi - 20


if __name__ == "__main__":
    tep = Path(__file__).resolve().parents[1] / "data" / "tailieu" / "hanhly.pdf"
    nguon = "https://www.vietnamairlines.com/go/vi/help-desk/common-topics/Baggage/checked-baggage-regulations"

    for so, doan in enumerate(chiadoan(tep, nguon), start=1):
        print(f"\nĐoạn {so} | {doan['tep']} | Trang {doan['trang']}")
        print(doan["noidung"])