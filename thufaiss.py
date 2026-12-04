import faiss
import numpy as np


def thu_tim_kiem():
    chu_de = ["Hành lý xách tay", "Hành lý ký gửi"]

    vector_faq = np.array([
        [1.0, 0.0],
        [0.0, 1.0],
    ], dtype="float32")

    vector_cau_hoi = np.array([[0.1, 0.9]], dtype="float32")

    faiss.normalize_L2(vector_faq)
    faiss.normalize_L2(vector_cau_hoi)

    chi_muc = faiss.IndexFlatIP(vector_faq.shape[1])
    chi_muc.add(vector_faq)

    diem, vi_tri = chi_muc.search(vector_cau_hoi, k=2)

    for hang, (vi_tri_faq, diem_faq) in enumerate(
        zip(vi_tri[0], diem[0]), start=1
    ):
        print(f"{hang}. {chu_de[vi_tri_faq]} | Điểm: {diem_faq:.3f}")


if __name__ == "__main__":
    thu_tim_kiem()