import streamlit as st

from pathlib import Path
from auth import seed_tai_khoan_mac_dinh
from database import init_db
from giaodien.congdong import hien_thi_cong_dong
from giaodien.dangnhap import hien_thi_dang_nhap
from giaodien.hoidap import hien_thi_hoi_dap
from giaodien.phieu import hien_thi_phieu
from giaodien.qlfaq import hien_thi_qlfaq
from giaodien.taikhoan import hien_thi_quan_ly_tai_khoan
from giaodien.thongke import hien_thi_thong_ke
from giaodien.tracuu import tracuu

st.set_page_config(page_title="Trợ lý hành lý", layout="wide")
init_db()
seed_tai_khoan_mac_dinh()

thumuc = Path(__file__).resolve().parent / "giaodien"

# (nhãn điều hướng, tiêu đề trang)
TRANG = {
    "khampa": ("Khám phá", "Khám phá"),
    "hoidap": ("Hỏi đáp", "Hỏi đáp"),
    "tracuu": ("Tra cứu", "Tra cứu hành lý"),
    "congdong": ("Cộng đồng", "Cộng đồng"),
    "phieu": ("Phiếu", "Phiếu hỗ trợ"),
    "faq": ("FAQ", "Quản lý FAQ"),
    "thongke": ("Thống kê", "Thống kê"),
    "taikhoan": ("Tài khoản", "Quản lý tài khoản"),
}

VAI_TRO_TRANG = {
    "khach": ["khampa", "hoidap", "tracuu", "congdong"],
    "nhan_vien": ["khampa", "hoidap", "tracuu", "congdong", "phieu"],
    "quan_tri": [
        "khampa",
        "hoidap",
        "tracuu",
        "congdong",
        "phieu",
        "faq",
        "thongke",
        "taikhoan",
    ],
}

TEN_VAI_TRO = {
    "khach": "Khách",
    "nhan_vien": "Nhân viên",
    "quan_tri": "Quản trị",
}


def chuyen(khoa):
    st.session_state["trang"] = khoa


def dang_xuat():
    st.session_state.pop("nguoi_dung", None)
    st.session_state.pop("trang", None)
    st.session_state.pop("lich_su_chat", None)
    st.session_state.pop("ngu_canh", None)


if "nguoi_dung" not in st.session_state:
    hien_thi_dang_nhap()
    st.stop()

nguoi_dung = st.session_state["nguoi_dung"]
vai_tro = nguoi_dung["role"]
cac_trang = VAI_TRO_TRANG[vai_tro]

st.html(thumuc / "tailwind.css")
st.html(thumuc / "header.css")

trai, phai = st.columns([3, 1], vertical_alignment="center")
with trai:
    st.html(thumuc / "header.html")
with phai:
    tai_khoan, dang_xuat_cot = st.columns([2, 1], vertical_alignment="center")
    with tai_khoan:
        st.markdown(
            f"👤 **{nguoi_dung['full_name']}** · {TEN_VAI_TRO[vai_tro]}"
        )
    with dang_xuat_cot:
        st.button(
            "Đăng xuất",
            on_click=dang_xuat,
            key="nut_dang_xuat",
            width="stretch",
        )

trang = st.segmented_control(
    "Điều hướng",
    options=cac_trang,
    format_func=lambda khoa: TRANG[khoa][0],
    default=cac_trang[0],
    key="trang",
    label_visibility="collapsed",
    width="stretch",
)

if trang == "khampa":
    st.html(thumuc / "trangchu.html")

    trai, giua, phai = st.columns([1, 2, 1])
    with giua:
        hoi, xem = st.columns(2)
        hoi.button(
            "Hỏi trợ lý",
            type="primary",
            width="stretch",
            on_click=chuyen,
            args=("hoidap",),
        )
        xem.button(
            "Tra cứu hành lý",
            width="stretch",
            on_click=chuyen,
            args=("tracuu",),
        )
elif trang == "hoidap":
    hien_thi_hoi_dap()
elif trang == "tracuu":
    tracuu()
elif trang == "congdong":
    hien_thi_cong_dong()
elif trang == "phieu":
    hien_thi_phieu()
elif trang == "faq":
    hien_thi_qlfaq()
elif trang == "taikhoan":
    hien_thi_quan_ly_tai_khoan()
else:
    hien_thi_thong_ke()
