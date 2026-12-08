from pathlib import Path
import subprocess

import pandas as pd
import streamlit as st

from database import DATA_DIR, connect


def kiemtra():
    chuongtrinh = Path(__file__).resolve().parents[1] / "congcu" / "cham.exe"
    if not chuongtrinh.is_file():
        st.caption("Để chấm bằng C++, biên dịch congcu/cham.cpp theo hướng dẫn trong README.")
        return
    cacbo = sorted((DATA_DIR / "ketqua").glob("ketqua-*.csv"))
    if not cacbo:
        st.info("Chạy danhgia.py để tạo bảng kết quả.")
        return
    tep = st.selectbox("Bộ kết quả", cacbo, format_func=lambda f: f.stem)
    if st.button("Chấm kết quả"):
        try:
            bang = pd.read_csv(tep)
            thongke = []
            for cot in ("tfidf", "faiss_quy_tac", "ket_hop", "theo_y"):
                dulieu = bang[["mong_doi", cot]].to_csv(header=False, index=False, sep=" ")
                kq = subprocess.run([str(chuongtrinh)], input=dulieu, text=True,
                                    capture_output=True, timeout=10, check=True)
                dung, tong, sai, chuyen = map(int, kq.stdout.split())
                thongke.append({"Phương pháp": cot, "Đúng / tổng": f"{dung}/{tong}",
                                "Trả lời nhầm / cần chuyển": f"{sai}/{chuyen}"})
            st.dataframe(thongke, hide_index=True)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            st.error("Chưa chấm được. Kiểm tra các cột CSV và bản biên dịch C++.")


def hien_thi_thong_ke():
    st.title("Thống kê hỗ trợ khách hàng")

    with st.expander("So sánh kết quả kiểm thử bằng C++"):
        kiemtra()

    with connect() as db:
        du_lieu = pd.read_sql_query("""
            SELECT
                i.id,
                i.created_at AS thoi_diem,
                i.outcome AS ket_qua,
                i.topic AS chu_de,
                t.status AS trang_thai_phieu
            FROM interaction AS i
            LEFT JOIN ticket AS t ON t.interaction_id = i.id
            ORDER BY i.id
        """, db)

    if du_lieu.empty:
        st.info("Chưa có lượt hỏi. Hãy gửi một câu hỏi ở trang Hỏi đáp.")
        return

    tong_luot = len(du_lieu)
    bot_tra_loi = int(du_lieu["ket_qua"].eq("answered").sum())
    chuyen_nhan_vien = int(du_lieu["ket_qua"].eq("handoff").sum())
    ty_le_chuyen = chuyen_nhan_vien / tong_luot
    phieu_moi = int(du_lieu["trang_thai_phieu"].eq("Mới").sum())

    cot1, cot2, cot3, cot4 = st.columns(4)
    cot1.metric("Tổng lượt hỏi", tong_luot)
    cot2.metric("Bot đã trả lời", bot_tra_loi)
    cot3.metric("Chuyển nhân viên", chuyen_nhan_vien)
    cot4.metric("Phiếu đang chờ", phieu_moi)

    st.caption(f"Tỷ lệ lượt hỏi chuyển cho nhân viên: {ty_le_chuyen:.1%}")

    thoi_diem = pd.to_datetime(du_lieu["thoi_diem"], utc=True)
    du_lieu["Ngày"] = thoi_diem.dt.tz_convert("Asia/Ho_Chi_Minh").dt.date

    st.subheader("Số lượt hỏi theo ngày")
    theo_ngay = (
        du_lieu.groupby("Ngày")
        .size()
        .reset_index(name="Số lượt hỏi")
    )
    st.bar_chart(theo_ngay, x="Ngày", y="Số lượt hỏi")

    st.subheader("Chủ đề bot đã trả lời")
    da_tra_loi = du_lieu[du_lieu["ket_qua"] == "answered"]

    if da_tra_loi.empty:
        st.info("Chưa có lượt nào được bot trả lời.")
    else:
        theo_chu_de = (
            da_tra_loi.groupby("chu_de")
            .size()
            .reset_index(name="Số lượt")
            .rename(columns={"chu_de": "Chủ đề"})
        )
        st.bar_chart(theo_chu_de, x="Chủ đề", y="Số lượt")
