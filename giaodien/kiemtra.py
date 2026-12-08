from pathlib import Path
import subprocess

import pandas as pd
import streamlit as st

from database import DATA_DIR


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

