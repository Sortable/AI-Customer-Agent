def nhan_dien_y(van_ban):
    noi_dung = " ".join(van_ban.casefold().split())

    tu_chi_may = ("laptop", "máy tính")
    tu_chi_vi_tri = ("cất đâu", "để đâu", "ở đâu", "để ở hành lý nào")

    if any(tu in noi_dung for tu in tu_chi_may):
        if any(tu in noi_dung for tu in tu_chi_vi_tri):
            return "noi_de_may"

    tu_chi_qua_co = (
        "bự quá", "to quá", "quá khổ", "quá cỡ",
        "vượt kích thước", "quá kích thước", "không mang vừa",
    )
    tu_chi_kich_thuoc = (
        "chiều ngang", "chiều dài", "chiều rộng", "chiều cao",
        "kích thước", "kích cỡ",
    )
    tu_chi_vuot = ("quá quy định", "vượt", "to hơn", "lớn hơn")
    tu_chi_xu_ly = ("xử lý", "làm sao", "làm gì")

    qua_co = any(tu in noi_dung for tu in tu_chi_qua_co)
    co_kich_thuoc = any(tu in noi_dung for tu in tu_chi_kich_thuoc)
    vuot_gioi_han = any(tu in noi_dung for tu in tu_chi_vuot)
    hoi_cach_xu_ly = any(tu in noi_dung for tu in tu_chi_xu_ly)

    if hoi_cach_xu_ly and (qua_co or (co_kich_thuoc and vuot_gioi_han)):
        return "xu_ly_qua_co"

    return None


def chon_theo_y(cau_hoi, faq_tfidf, faq_faiss):
    if faq_faiss is None:
        return None

    noi_dung = " ".join(cau_hoi.casefold().split())

    hoi_cua = any(cum in noi_dung for cum in ("cửa số mấy", "cửa nào", "cổng nào", "cổng số mấy"))
    if hoi_cua and any(cum in noi_dung for cum in ("chuyến bay", "khởi hành", "lên máy bay")):
        return None

    dau_hieu_ho_so = (
        "yêu cầu của tôi", "yêu cầu của mình", "yêu cầu của em",
        "đăng ký của tôi", "đăng ký của mình", "đăng ký của em",
        "đã đăng ký", "đã gửi yêu cầu",
    )
    dau_hieu_trang_thai = (
        "duyệt chưa", "duyệt chưa ạ", "đã duyệt",
        "xác nhận chưa", "đã xác nhận", "trạng thái", "tình trạng",
        "chấp nhận chưa",
    )

    hoi_ho_so_rieng = any(cum in noi_dung for cum in dau_hieu_ho_so)
    hoi_trang_thai = any(cum in noi_dung for cum in dau_hieu_trang_thai)

    if hoi_ho_so_rieng and hoi_trang_thai:
        return None

    tu_chi_so_luong = (
        "mấy laptop", "bao nhiêu laptop",
        "mấy chiếc", "bao nhiêu chiếc",
        "mấy máy", "bao nhiêu máy",
        "hai chiếc", "hai máy",
    )
    tu_chi_hang_khac = ("hãng khác", "hãng bay khác", "hãng hàng không khác")
    tu_chi_thu_phi = ("phụ thu", "đóng phí", "nộp phí", "thanh toán phí")
    tu_chi_do_that_lac = ("bỏ quên", "thất lạc", "để quên", "tìm lại")
    tu_chi_cach_tinh_kien = ("kiện riêng", "tính là một kiện", "tính thành một kiện")

    ngoai_pham_vi = (
        tu_chi_so_luong + tu_chi_hang_khac + tu_chi_thu_phi
        + tu_chi_do_that_lac + tu_chi_cach_tinh_kien
    )
    if any(tu in noi_dung for tu in ngoai_pham_vi):
        return None

    if faq_tfidf is not None:
        return faq_faiss

    y_khach = nhan_dien_y(cau_hoi)
    y_faq = nhan_dien_y(faq_faiss["question"])

    if y_khach is not None and y_khach == y_faq:
        return faq_faiss

    return None