import pandas as pd
import sys
from database import DATA_DIR, connect
from sentence_transformers import SentenceTransformer

from xuly.locy import chon_theo_y
from xuly.retrieval import find_faq
from xuly.timlocal import chon_faq, tao_chi_muc, tim_theo_nghia

def chay_danh_gia():
    ten_bo = sys.argv[1] if len(sys.argv) > 1 else "botest.csv"
    tep_test = DATA_DIR / "kiemthu" / ten_bo
    bo_test = pd.read_csv(tep_test, encoding="utf-8-sig")

    with connect() as db:
        danh_sach = db.execute("""
            SELECT id, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

    if not danh_sach or bo_test.empty:
        print("Cần có dữ liệu trong cả bảng FAQ và file botest.csv.")
        return

    ma_hien_co = {faq["id"] for faq in danh_sach}
    ma_thieu = set(bo_test["mong_doi"]) - ma_hien_co - {0}
    if ma_thieu:
        print("Các ID trong bộ kiểm thử chưa có trong SQLite:", ma_thieu)
        return

    print("Đang nạp mô hình và tạo chỉ mục...")
    mo_hinh = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")
    chi_muc = tao_chi_muc(mo_hinh, danh_sach)
    cac_dong = []

    for mau in bo_test.itertuples(index=False):
        faq_cu, _ = find_faq(mau.cau_hoi, danh_sach)
        ket_qua = tim_theo_nghia(mo_hinh, chi_muc, danh_sach, mau.cau_hoi)
        faq_moi, ly_do = chon_faq(mau.cau_hoi, ket_qua)
        faq_ket_hop = faq_moi if faq_cu is not None else None
        faq_theo_y = chon_theo_y(mau.cau_hoi, faq_cu, faq_moi)

        cac_dong.append({
            "cau_hoi": mau.cau_hoi,
            "mong_doi": mau.mong_doi,
            "tfidf": faq_cu["id"] if faq_cu is not None else 0,
            "faiss_quy_tac": faq_moi["id"] if faq_moi is not None else 0,
            "ket_hop": faq_ket_hop["id"] if faq_ket_hop is not None else 0,
            "theo_y": faq_theo_y["id"] if faq_theo_y is not None else 0,
            "diem_faiss": round(ket_qua[0][1], 3),
            "ly_do": ly_do,
        })

    bang = pd.DataFrame(cac_dong)
    thu_muc_ket_qua = DATA_DIR / "ketqua"
    thu_muc_ket_qua.mkdir(exist_ok=True)
    duong_dan = thu_muc_ket_qua / f"ketqua-{tep_test.stem}.csv"    
    bang.to_csv(duong_dan, index=False, encoding="utf-8-sig")

    can_chuyen = bang["mong_doi"].eq(0)
    for cot in ["tfidf", "faiss_quy_tac", "ket_hop", "theo_y"]:
        dung = bang[cot].eq(bang["mong_doi"])
        tra_loi_thieu_can_cu = can_chuyen & bang[cot].ne(0)

        print(f"\nPhiên bản: {cot}")
        print(f"Đúng quyết định và đúng FAQ: {dung.sum()}/{len(bang)}")
        print(
            "Trả lời khi đáng lẽ phải chuyển: "
            f"{tra_loi_thieu_can_cu.sum()}/{can_chuyen.sum()}"
        )

    print(f"\nĐã lưu kết quả tại: {duong_dan}")


if __name__ == "__main__":
    chay_danh_gia()