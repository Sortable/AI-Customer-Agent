import sqlite3

import streamlit as st

from auth import (
    doc_tai_khoan,
    doi_mat_khau,
    doi_vai_tro,
    tao_tai_khoan,
    xoa_tai_khoan,
)

VAI_TRO = {
    "khach": "Khách",
    "nhan_vien": "Nhân viên",
    "quan_tri": "Quản trị",
}


def _danh_sach_bang(danh_sach):
    return [
        {
            "ID": tk["id"],
            "Tên đăng nhập": tk["username"],
            "Họ tên": tk["full_name"],
            "Vai trò": VAI_TRO[tk["role"]],
            "Tạo lúc (UTC)": tk["created_at"],
        }
        for tk in danh_sach
    ]


def hien_thi_quan_ly_tai_khoan():
    st.title("Quản lý tài khoản")

    nguoi_dung = st.session_state["nguoi_dung"]

    if "thong_bao_tk" in st.session_state:
        st.success(st.session_state.pop("thong_bao_tk"))

    danh_sach = doc_tai_khoan()
    st.dataframe(_danh_sach_bang(danh_sach), hide_index=True)

    tab_them, tab_doi, tab_xoa = st.tabs(
        ["Thêm tài khoản", "Đổi vai trò / mật khẩu", "Xóa tài khoản"]
    )

    with tab_them:
        with st.form("them_tai_khoan", clear_on_submit=True):
            ten = st.text_input("Tên đăng nhập")
            ho_ten = st.text_input("Họ tên")
            mat_khau = st.text_input("Mật khẩu", type="password")
            vai_tro = st.selectbox(
                "Vai trò", list(VAI_TRO), format_func=VAI_TRO.get
            )
            gui = st.form_submit_button("Tạo tài khoản")

        if gui:
            if not (ten.strip() and ho_ten.strip() and mat_khau):
                st.error("Vui lòng điền đủ thông tin.")
            elif len(mat_khau) < 6:
                st.error("Mật khẩu cần ít nhất 6 ký tự.")
            else:
                try:
                    ma = tao_tai_khoan(
                        ten.strip(), ho_ten.strip(), mat_khau, vai_tro
                    )
                except sqlite3.IntegrityError:
                    st.error("Tên đăng nhập đã tồn tại.")
                else:
                    st.session_state["thong_bao_tk"] = (
                        f"Đã tạo tài khoản #{ma}."
                    )
                    st.rerun()

    with tab_doi:
        if not danh_sach:
            st.info("Chưa có tài khoản để chỉnh sửa.")
            return

        theo_ma = {tk["id"]: tk for tk in danh_sach}
        ma = st.selectbox(
            "Chọn tài khoản",
            options=list(theo_ma),
            format_func=lambda x: f"{x} · {theo_ma[x]['username']}",
        )

        vai_tro_cu = theo_ma[ma]["role"]
        vai_tro_moi = st.selectbox(
            "Đổi vai trò",
            options=list(VAI_TRO),
            index=list(VAI_TRO).index(vai_tro_cu),
            format_func=VAI_TRO.get,
        )

        if vai_tro_moi != vai_tro_cu:
            khong_duoc = (
                ma == nguoi_dung["id"] and vai_tro_moi != "quan_tri"
            )
            if khong_duoc:
                st.warning("Bạn không thể tự hạ vai trò của chính mình.")
            elif st.button("Cập nhật vai trò"):
                doi_vai_tro(ma, vai_tro_moi)
                st.session_state["thong_bao_tk"] = (
                    f"Đã đổi vai trò tài khoản #{ma} thành {VAI_TRO[vai_tro_moi]}."
                )
                st.rerun()

        mat_khau_moi = st.text_input(
            "Đặt lại mật khẩu (để trống nếu không đổi)",
            type="password",
        )
        if mat_khau_moi:
            if len(mat_khau_moi) < 6:
                st.error("Mật khẩu cần ít nhất 6 ký tự.")
            elif st.button("Đặt lại mật khẩu"):
                doi_mat_khau(ma, mat_khau_moi)
                st.session_state["thong_bao_tk"] = (
                    f"Đã đặt lại mật khẩu cho tài khoản #{ma}."
                )
                st.rerun()

    with tab_xoa:
        if not danh_sach:
            st.info("Chưa có tài khoản để xóa.")
            return

        ma_xoa = st.selectbox(
            "Chọn tài khoản cần xóa",
            options=list(theo_ma),
            key="chon_xoa_tai_khoan",
            format_func=lambda x: f"{x} · {theo_ma[x]['username']}",
        )

        if ma_xoa == nguoi_dung["id"]:
            st.warning("Bạn không thể xóa tài khoản đang đăng nhập.")
        else:
            xac_nhan = st.checkbox(
                "Tôi muốn xóa tài khoản này",
                key=f"xoa_tai_khoan_{ma_xoa}",
            )
            if st.button("Xóa tài khoản", disabled=not xac_nhan):
                xoa_tai_khoan(ma_xoa)
                st.session_state["thong_bao_tk"] = (
                    f"Đã xóa tài khoản #{ma_xoa}."
                )
                st.rerun()
