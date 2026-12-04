import os

import faiss
import numpy as np
from openai import APIConnectionError, APIStatusError, OpenAI

from database import connect


def tao_vector(may_khach, van_ban):
    phan_hoi = may_khach.embeddings.create(
        model="text-embedding-3-small",
        input=van_ban,
    )

    ket_qua = sorted(phan_hoi.data, key=lambda muc: muc.index)
    vector = np.array([muc.embedding for muc in ket_qua], dtype="float32")
    faiss.normalize_L2(vector)
    return vector


def tao_chi_muc(may_khach, danh_sach):
    van_ban = [
        f"Câu hỏi: {faq['question']}\nTrả lời: {faq['answer']}"
        for faq in danh_sach
    ]

    vector = tao_vector(may_khach, van_ban)
    chi_muc = faiss.IndexFlatIP(vector.shape[1])
    chi_muc.add(vector)
    return chi_muc


def tim_theo_nghia(may_khach, cau_hoi, chi_muc, danh_sach):
    vector = tao_vector(may_khach, [cau_hoi])
    so_ket_qua = min(3, len(danh_sach))
    diem, vi_tri = chi_muc.search(vector, so_ket_qua)

    return [
        (danh_sach[int(i)], float(d))
        for i, d in zip(vi_tri[0], diem[0])
    ]


def chay_thu():
    with connect() as db:
        danh_sach = db.execute("""
            SELECT id, topic, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

    if not danh_sach:
        print("Kho FAQ đang trống. Hãy nhập dữ liệu trước.")
        return

    if not os.getenv("OPENAI_API_KEY"):
        print("Terminal này chưa có OPENAI_API_KEY. Hãy thực hiện bước 2.")
        return

    may_khach = OpenAI(timeout=30.0)
    chi_muc = tao_chi_muc(may_khach, danh_sach)
    print(f"Đã tạo chỉ mục cho {chi_muc.ntotal} FAQ.")

    while True:
        cau_hoi = input("\nNhập câu hỏi (Enter để thoát): ").strip()
        if not cau_hoi:
            break

        ket_qua = tim_theo_nghia(may_khach, cau_hoi, chi_muc, danh_sach)

        for hang, (faq, diem) in enumerate(ket_qua, start=1):
            print(f"\n{hang}. FAQ #{faq['id']} | Điểm: {diem:.3f}")
            print("Câu hỏi:", faq["question"])
            print("Trả lời:", faq["answer"])
            print("Nguồn:", faq["source_url"])


if __name__ == "__main__":
    try:
        chay_thu()
    except APIConnectionError:
        print("Chưa kết nối được OpenAI API. Hãy kiểm tra kết nối mạng.")
    except APIStatusError as loi:
        print(f"OpenAI API trả về lỗi {loi.status_code}: {loi.message}")