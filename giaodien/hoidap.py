from pathlib import Path
import streamlit as st

from xuly.locy import chon_theo_y
from xuly.ngucanh import mo_rong_cau_hoi, sap_xep_theo_chu_de
from xuly.retrieval import find_faq
from xuly.timlocal import chon_faq, tao_chi_muc, tim_theo_nghia

from database import connect, save_result
from sentence_transformers import SentenceTransformer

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

def xu_ly_cau_hoi(cau_hoi, can_nhan_vien, ngu_canh=None):
    faq = None
    diem = None
    cau_hoi_mo_rong = cau_hoi
    chu_de_truoc = None

    if not can_nhan_vien:
        danh_sach_faq = doc_danh_sach_faq()

        if danh_sach_faq:
            cau_hoi_mo_rong, chu_de_truoc = mo_rong_cau_hoi(
                cau_hoi, ngu_canh
            )
            noi_dung_faq = tuple(
                (muc["question"], muc["answer"])
                for muc in danh_sach_faq
            )

            with st.spinner("Đang tra cứu chính sách..."):
                chi_muc = nap_chi_muc(noi_dung_faq)
                ket_qua = tim_theo_nghia(
                    nap_mo_hinh(), chi_muc, danh_sach_faq, cau_hoi_mo_rong
                )

            ket_qua = sap_xep_theo_chu_de(ket_qua, chu_de_truoc)

            faq_faiss, _ = chon_faq(cau_hoi, ket_qua)
            faq_tfidf, _ = find_faq(cau_hoi_mo_rong, danh_sach_faq)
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
        return {
            "tra_loi": faq["answer"],
            "nguon": faq["source_url"],
            "faq": {
                "cau_hoi": faq["question"],
                "chu_de": faq["topic"],
                "diem": diem,
            },
        }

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

    return {
        "tra_loi": f"{tra_loi} Mã phiếu: #{ma_phieu}.",
        "nguon": None,
        "faq": None,
    }


def hien_thi_hoi_dap():
    thu_muc = Path(__file__).resolve().parent
    st.html(thu_muc / "tailwind.css")
    st.html(thu_muc / "modau.html")
    with st.expander("Tính tổng kích thước vali"):
        st.html(thu_muc / "dovali.html", unsafe_allow_javascript=True)

    hinh_thuc = st.radio(
        "Bạn cần hỗ trợ gì?",
        ["Tra cứu chính sách hành lý", "Nhờ nhân viên hỗ trợ"],
        horizontal=True,
    )

    lich_su = st.session_state.setdefault("lich_su_chat", [])
    ngu_canh = st.session_state.setdefault(
        "ngu_canh",
        {"cau_hoi_truoc": None, "chu_de_truoc": None},
    )

    for tin_nhan in lich_su:
        with st.chat_message(tin_nhan["vai_tro"]):
            st.write(tin_nhan["noi_dung"])
            if tin_nhan.get("faq"):
                faq = tin_nhan["faq"]
                st.caption(
                    f"Khớp với FAQ “{faq['cau_hoi']}” · "
                    f"mức khớp {faq['diem']:.0%}"
                )
            if tin_nhan.get("nguon"):
                st.markdown(f"[Xem nguồn chính sách]({tin_nhan['nguon']})")

    cau_hoi = st.chat_input("Nhập câu hỏi của bạn")
    if not cau_hoi or not cau_hoi.strip():
        return

    cau_hoi = cau_hoi.strip()
    can_nhan_vien = hinh_thuc == "Nhờ nhân viên hỗ trợ"
    ket_qua = xu_ly_cau_hoi(cau_hoi, can_nhan_vien, ngu_canh)

    lich_su.append({"vai_tro": "user", "noi_dung": cau_hoi})
    lich_su.append({
        "vai_tro": "assistant",
        "noi_dung": ket_qua["tra_loi"],
        "nguon": ket_qua["nguon"],
        "faq": ket_qua["faq"],
    })

    ngu_canh["cau_hoi_truoc"] = cau_hoi
    ngu_canh["chu_de_truoc"] = (
        ket_qua["faq"]["chu_de"] if ket_qua["faq"] else None
    )

    st.rerun()
