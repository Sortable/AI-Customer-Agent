import sqlite3

import streamlit as st

from database import connect


def tim_faq(tu_khoa):
    with connect() as db:
        danh_sach = db.execute("""
            SELECT id, topic, question, answer, source_url
            FROM faq
            ORDER BY id
        """).fetchall()

    tu_khoa = tu_khoa.strip().casefold()
    return [
        muc for muc in danh_sach
        if tu_khoa in muc["question"].casefold()
        or tu_khoa in muc["topic"].casefold()
    ]


def hien_thi_qlfaq():
    st.title("Quản lý FAQ")

    if "thong_bao_faq" in st.session_state:
        st.success(st.session_state.pop("thong_bao_faq"))

    tu_khoa = st.text_input("Tìm theo câu hỏi hoặc chủ đề")
    danh_sach = tim_faq(tu_khoa)

    if danh_sach:
        st.dataframe(
            [
                {
                    "ID": muc["id"],
                    "Chủ đề": muc["topic"],
                    "Câu hỏi": muc["question"],
                    "Câu trả lời": muc["answer"],
                    "Nguồn": muc["source_url"],
                }
                for muc in danh_sach
            ],
            hide_index=True,
        )
    else:
        st.info("Chưa có FAQ phù hợp.")

    thao_tac = st.radio("Thao tác", ["Thêm", "Sửa", "Xóa"], horizontal=True)
    muc = {"topic": "", "question": "", "answer": "", "source_url": ""}
    ma = None

    if thao_tac != "Thêm":
        if not danh_sach:
            return

        theo_ma = {dong["id"]: dong for dong in danh_sach}
        ma = st.selectbox(
            "Chọn FAQ",
            options=list(theo_ma),
            format_func=lambda gia_tri: f"{gia_tri} · {theo_ma[gia_tri]['question']}",
        )
        muc = theo_ma[ma]

    if thao_tac == "Xóa":
        xac_nhan = st.checkbox("Tôi muốn xóa FAQ này", key=f"xoa_{ma}")

        if st.button("Xóa FAQ", disabled=not xac_nhan):
            with connect() as db:
                db.execute("DELETE FROM faq WHERE id = ?", (ma,))
            st.session_state["thong_bao_faq"] = f"Đã xóa FAQ số {ma}."
            st.rerun()
        return

    with st.form(f"faq_{thao_tac}_{ma}", clear_on_submit=False):
        chu_de = st.text_input("Chủ đề", value=muc["topic"]).strip()
        cau_hoi = st.text_input("Câu hỏi", value=muc["question"]).strip()
        tra_loi = st.text_area("Câu trả lời", value=muc["answer"]).strip()
        nguon = st.text_input("Đường dẫn nguồn", value=muc["source_url"]).strip()
        luu = st.form_submit_button("Lưu FAQ")

    if not luu:
        return

    if not all([chu_de, cau_hoi, tra_loi, nguon]):
        st.error("Vui lòng điền đủ bốn ô trước khi lưu.")
        return

    if not nguon.startswith("https://"):
        st.error("Đường dẫn nguồn cần bắt đầu bằng https://")
        return

    try:
        with connect() as db:
            if thao_tac == "Thêm":
                ket_qua = db.execute("""
                    INSERT INTO faq (topic, question, answer, source_url)
                    VALUES (?, ?, ?, ?)
                """, (chu_de, cau_hoi, tra_loi, nguon))
                thong_bao = f"Đã thêm FAQ số {ket_qua.lastrowid}."
            else:
                db.execute("""
                    UPDATE faq
                    SET topic = ?, question = ?, answer = ?, source_url = ?
                    WHERE id = ?
                """, (chu_de, cau_hoi, tra_loi, nguon, ma))
                thong_bao = f"Đã cập nhật FAQ số {ma}."
    except sqlite3.IntegrityError:
        st.error("Câu hỏi này đã tồn tại. Chọn Sửa để cập nhật FAQ hiện có.")
        return

    st.session_state["thong_bao_faq"] = thong_bao
    st.rerun()