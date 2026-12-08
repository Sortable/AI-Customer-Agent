import streamlit as st

from database import connect


def doc_phieu(trang_thai):
    with connect() as db:
        return db.execute("""
            SELECT t.id, i.question, i.created_at
            FROM ticket AS t
            JOIN interaction AS i ON i.id = t.interaction_id
            WHERE t.status = ?
            ORDER BY t.id DESC
        """, (trang_thai,)).fetchall()


def hien_thi_phieu():
    st.title("Phiếu hỗ trợ")

    if "thong_bao_phieu" in st.session_state:
        st.success(st.session_state.pop("thong_bao_phieu"))

    trang_thai = st.radio(
        "Lọc theo trạng thái",
        ["Mới", "Đã xử lý"],
        horizontal=True,
    )
    danh_sach = doc_phieu(trang_thai)

    if not danh_sach:
        st.info(f"Chưa có phiếu ở trạng thái “{trang_thai}”.")
        return

    st.dataframe(
        [
            {
                "Mã phiếu": phieu["id"],
                "Câu hỏi của khách": phieu["question"],
                "Thời điểm tạo (UTC)": phieu["created_at"],
            }
            for phieu in danh_sach
        ],
        hide_index=True,
    )

    if trang_thai == "Mới":
        theo_ma = {phieu["id"]: phieu for phieu in danh_sach}
        ma_phieu = st.selectbox("Chọn mã phiếu cần xử lý", list(theo_ma))
        st.write("**Câu hỏi của khách**")
        st.write(theo_ma[ma_phieu]["question"])

        if st.button("Đánh dấu đã xử lý"):
            with connect() as db:
                ket_qua = db.execute("""
                    UPDATE ticket
                    SET status = 'Đã xử lý'
                    WHERE id = ? AND status = 'Mới'
                """, (ma_phieu,))

            if ket_qua.rowcount == 1:
                thong_bao = f"Đã chuyển phiếu #{ma_phieu} sang trạng thái Đã xử lý."
            else:
                thong_bao = f"Phiếu #{ma_phieu} đã được xử lý trước đó."

            st.session_state["thong_bao_phieu"] = thong_bao
            st.rerun()