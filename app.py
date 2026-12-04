import streamlit as st

from database import init_db
from hoidap import hien_thi_hoi_dap
from phieu import hien_thi_phieu
from qlfaq import hien_thi_qlfaq
from thongke import hien_thi_thong_ke

st.set_page_config(page_title="Trợ lý hành lý")
init_db()

trang = st.sidebar.radio(
    "Chức năng",
    ["Hỏi đáp", "Quản lý FAQ", "Phiếu hỗ trợ", "Thống kê"],
)

if trang == "Hỏi đáp":
    hien_thi_hoi_dap()
elif trang == "Quản lý FAQ":
    hien_thi_qlfaq()
elif trang == "Phiếu hỗ trợ":
    hien_thi_phieu()
else:
    hien_thi_thong_ke()