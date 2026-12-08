import json
import re
import requests
from pathlib import Path

from sentence_transformers import SentenceTransformer

from xuly.chiadoan import chiadoan
from xuly.timlocal import tao_chi_muc, tim_theo_nghia


def choncau(cauhoi, vanban):

    cau = " ".join(cauhoi.casefold().split())
    hoitien = re.search(
        r"\b(?:bao nhiêu (?:tiền|đồng|nghìn|ngàn|triệu|vnd|vnđ)"
        r"|mấy (?:trăm )?(?:đồng|nghìn|ngàn|triệu)"
        r"|(?:phí|giá|phụ thu).{0,40}bao nhiêu"
        r"|(?:mức phí|mức phụ thu|báo giá))\b",
        cau,
    )
    if hoitien:
        return None
    
    cacphan = re.split(r"(?<=[.!?])\s+|\s+\d+\.\s+", vanban)
    caccau = [cau.strip() for cau in cacphan if len(cau.strip()) > 3]

    if not caccau:
        return None

    dulieu = {
        "cauhoi": cauhoi,
        "cac_cau": dict(enumerate(caccau, 1)),
    }

    phanhoi = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "qwen2.5:3b",
            "stream": False,
            "options": {"temperature": 0},
            "format": {
                "type": "object",
                "properties": {"chon": {"type": "integer"}},
                "required": ["chon"],
            },
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Chọn số thứ tự của một câu chứa đáp án trực tiếp. "
                        "Nếu không có đáp án hoặc cần tra cứu tình trạng cá nhân, chọn 0. "
                        "Nếu hỏi số tiền, chỉ chọn khi có đúng số tiền."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(dulieu, ensure_ascii=False),
                },
            ],
        },
        timeout=(5, 90),
    )
    phanhoi.raise_for_status()

    try:
        so = json.loads(phanhoi.json()["message"]["content"])["chon"]
    except (KeyError, TypeError, ValueError):
        return None

    if type(so) is int and 1 <= so <= len(caccau):
        return caccau[so - 1]

    return None

def chay():
    tep = Path(__file__).resolve().parents[1] / "data" / "tailieu" / "hanhly.pdf"
    nguon = "https://www.vietnamairlines.com/go/vi/help-desk/common-topics/Baggage/checked-baggage-regulations"
    cacdoan = list(chiadoan(tep, nguon))

    if not cacdoan:
        print("PDF chưa có đoạn văn bản để tìm kiếm.")
        return

    mohinh = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")
    dulieu = [{"question": "", "answer": doan["noidung"]} for doan in cacdoan]
    chimuc = tao_chi_muc(mohinh, dulieu)
    print(f"Đã lập chỉ mục cho {chimuc.ntotal} đoạn trong {tep.name}.")

    while True:
        cauhoi = input("\nNhập câu hỏi (Enter để thoát): ").strip()
        if not cauhoi:
            break

        ketqua = tim_theo_nghia(mohinh, chimuc, cacdoan, cauhoi)
        if not ketqua:
            print("CHUYỂN NHÂN VIÊN | Không tìm thấy đoạn tài liệu.")
            continue

        doan, diem = ketqua[0]
        print(f"Đoạn đang xét: {doan['tep']} | Trang {doan['trang']} | Điểm {diem:.3f}")

        try:
            traloi = choncau(cauhoi, doan["noidung"])
        except requests.RequestException as loi:
            print(f"Không gọi được Ollama: {loi}")
            continue

        if traloi:
            print("TRẢ LỜI |", traloi)
            print(f"Nguồn: {doan['tep']}, trang {doan['trang']}")
            print(doan["nguon"])
        else:
            print("CHUYỂN NHÂN VIÊN | Đoạn tài liệu chưa đủ để trả lời.")

if __name__ == "__main__":
    chay()