import faiss
from sentence_transformers import SentenceTransformer

from database import connect


def tao_chi_muc(mo_hinh, danh_sach):
    van_ban = [
        f"passage: {faq['question']} {faq['answer']}"
        for faq in danh_sach
    ]
    vector = mo_hinh.encode(
        van_ban,
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype("float32")

    chi_muc = faiss.IndexFlatIP(vector.shape[1])
    chi_muc.add(vector)
    return chi_muc


def tim_theo_nghia(mo_hinh, chi_muc, danh_sach, cau_hoi):
    vector = mo_hinh.encode(
        [f"query: {cau_hoi}"],
        normalize_embeddings=True,
        convert_to_numpy=True,
    ).astype("float32")

    diem, vi_tri = chi_muc.search(vector, min(3, len(danh_sach)))
    return [
        (danh_sach[int(i)], float(d))
        for i, d in zip(vi_tri[0], diem[0])
    ]

def chon_faq(cau_hoi, ket_qua):
    if not ket_qua:
        return None, "Kho FAQ chưa có kết quả."

    noi_dung = " ".join(cau_hoi.casefold().split())

    cum_tu_phi = (
        "bao nhiêu tiền", "mức phí", "phí bao nhiêu",
        "tính phí", "mất phí", "giá bao nhiêu", "trả thêm",
    )
    if any(cum_tu in noi_dung for cum_tu in cum_tu_phi):
        return None, "Hai FAQ hiện tại chưa cung cấp thông tin về phí."

    cum_tu_tra_cuu = (
        "đang ở sân bay nào", "hiện đang ở đâu",
        "tra cứu vị trí", "đã tìm thấy", "đã đến nơi chưa",
    )
    if any(cum_tu in noi_dung for cum_tu in cum_tu_tra_cuu):
        return None, "Yêu cầu cần tra cứu tình trạng hành lý của khách."

    faq, diem = ket_qua[0]

    if diem < 0.80:
        return None, "Điểm tìm kiếm thấp hơn ngưỡng thử nghiệm 0.80."

    return faq, "FAQ đứng đầu đạt ngưỡng và câu hỏi đã qua các quy tắc kiểm tra."

def chay_thu():
    with connect() as db:
        danh_sach = db.execute("""
            SELECT id, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

    if not danh_sach:
        print("Kho FAQ đang trống.")
        return

    print("Đang nạp mô hình tiếng Việt đa ngôn ngữ...")
    mo_hinh = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")
    chi_muc = tao_chi_muc(mo_hinh, danh_sach)
    print(f"Đã tạo chỉ mục cho {chi_muc.ntotal} FAQ.")

    while True:
        cau_hoi = input("\nNhập câu hỏi (Enter để thoát): ").strip()
        if not cau_hoi:
            break

        ket_qua = tim_theo_nghia(mo_hinh, chi_muc, danh_sach, cau_hoi)
        faq, ly_do = chon_faq(cau_hoi, ket_qua)

        if ket_qua:
            ung_vien, diem = ket_qua[0]
            print(f"\nỨng viên đầu: FAQ #{ung_vien['id']} | Điểm: {diem:.3f}")

        print("Lý do:", ly_do)

        if faq is None:
            print("Quyết định: CHUYỂN NHÂN VIÊN")
        else:
            print("Quyết định: TRẢ LỜI")
            print("Trả lời:", faq["answer"])
            print("Nguồn:", faq["source_url"])


if __name__ == "__main__":
    chay_thu()