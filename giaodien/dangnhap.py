from pathlib import Path

import streamlit as st

from auth import xac_thuc


def hien_thi_dang_nhap():
    thu_muc = Path(__file__).resolve().parent
    st.html(thu_muc / "assets" / "dangnhap.css")
    st.html(thu_muc / "assets" / "dangnhap.html")

    _, cot, _ = st.columns([1, 2, 1])
    with cot:
        with st.form("dang_nhap", clear_on_submit=False):
            ten_dang_nhap = st.text_input("Tên đăng nhập")
            mat_khau = st.text_input("Mật khẩu", type="password")
            da_gui = st.form_submit_button(
                "Đăng nhập", type="primary", width="stretch"
            )

        if da_gui:
            nguoi_dung = xac_thuc(ten_dang_nhap.strip(), mat_khau)
            if nguoi_dung is None:
                st.error("Sai tên đăng nhập hoặc mật khẩu.")
            else:
                st.session_state["nguoi_dung"] = dict(nguoi_dung)
                st.session_state.pop("trang", None)
                st.rerun()

        st.caption(
            "Tài khoản demo: admin / admin123 · nhanvien / nhanvien123 "
            "· khach / khach123"
        )
