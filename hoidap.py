import streamlit as st

from locy import chon_theo_y
from retrieval import find_faq

from database import connect, save_result
from sentence_transformers import SentenceTransformer
from timlocal import chon_faq, tao_chi_muc, tim_theo_nghia

def doc_danh_sach_faq():
    with connect() as db:
        return db.execute("""
            SELECT id, topic, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

@st.cache_resource
def nap_mo_hinh():
    return SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")


@st.cache_resource(max_entries=2)
def nap_chi_muc(noi_dung_faq):
    danh_sach = [
        {"question": cau_hoi, "answer": tra_loi}
        for cau_hoi, tra_loi in noi_dung_faq
    ]
    return tao_chi_muc(nap_mo_hinh(), danh_sach)

def xu_ly_cau_hoi(cau_hoi, can_nhan_vien):
    faq = None
    diem = None

    if not can_nhan_vien:
        danh_sach_faq = doc_danh_sach_faq()

        if danh_sach_faq:
            noi_dung_faq = tuple(
                (muc["question"], muc["answer"])
                for muc in danh_sach_faq
            )

            with st.spinner("Đang tra cứu chính sách..."):
                chi_muc = nap_chi_muc(noi_dung_faq)
                ket_qua = tim_theo_nghia(
                    nap_mo_hinh(), chi_muc, danh_sach_faq, cau_hoi
                )

            faq_faiss, _ = chon_faq(cau_hoi, ket_qua)
            faq_tfidf, _ = find_faq(cau_hoi, danh_sach_faq)
            faq = chon_theo_y(cau_hoi, faq_tfidf, faq_faiss)
            if ket_qua:
                diem = ket_qua[0][1]

    if faq is not None:
        save_result(
            question=cau_hoi,
            answer=faq["answer"],
            outcome="answered",
            topic=faq["topic"],
            url=faq["source_url"],
            score=diem,
        )
        return faq["answer"], faq["source_url"]

    if can_nhan_vien:
        tra_loi = "Yêu cầu của bạn đã được ghi nhận để nhân viên xem xét."
    else:
        tra_loi = "Mình chưa tìm thấy câu trả lời phù hợp trong kho FAQ. Yêu cầu của bạn đã được ghi nhận để nhân viên xem xét."

    ma_phieu = save_result(
        question=cau_hoi,
        answer=tra_loi,
        outcome="handoff",
        score=diem,
    )

    return f"{tra_loi} Mã phiếu: #{ma_phieu}.", None


def hien_thi_hoi_dap():
    st.title("Trợ lý hành lý")

    hinh_thuc = st.radio(
        "Bạn cần hỗ trợ gì?",
        ["Tra cứu chính sách hành lý", "Nhờ nhân viên hỗ trợ"],
    )

    lich_su = st.session_state.setdefault("lich_su_chat", [])

    for tin_nhan in lich_su:
        with st.chat_message(tin_nhan["vai_tro"]):
            st.write(tin_nhan["noi_dung"])
            if tin_nhan.get("nguon"):
                st.markdown(f"[Xem nguồn chính sách]({tin_nhan['nguon']})")

    cau_hoi = st.chat_input("Nhập câu hỏi của bạn")
    if not cau_hoi or not cau_hoi.strip():
        return

    cau_hoi = cau_hoi.strip()
    can_nhan_vien = hinh_thuc == "Nhờ nhân viên hỗ trợ"
    tra_loi, nguon = xu_ly_cau_hoi(cau_hoi, can_nhan_vien)

    lich_su.extend([
        {"vai_tro": "user", "noi_dung": cau_hoi},
        {"vai_tro": "assistant", "noi_dung": tra_loi, "nguon": nguon},
    ])
    st.rerun()