DAU_HIEU_NOI_TIEP = (
    "còn", "vậy", "thế", "nó", "kia", "cái đó",
    "thì sao", "thì như thế nào", "thì làm sao", "như vậy",
)

# Khi câu hỏi đã nêu rõ chủ đề mới thì không kế thừa ngữ cảnh câu trước.
TU_CHU_DE_MOI = (
    "hành lý", "ký gửi", "xách tay", "dụng cụ", "thể thao",
    "máy tính", "laptop", "vali", "kiện", "trọng lượng",
    "kích thước", "kích cỡ", "chiều dài", "chiều rộng", "chiều cao",
)

MUC_TANG_CHU_DE = 0.05


def _la_cau_noi_tiep(cau_hoi):
    noi_dung = " ".join(cau_hoi.casefold().split())
    if len(noi_dung.split()) > 7:
        return False
    return any(tu in noi_dung for tu in DAU_HIEU_NOI_TIEP)


def mo_rong_cau_hoi(cau_hoi, ngu_canh):
    if not ngu_canh or not _la_cau_noi_tiep(cau_hoi):
        return cau_hoi, None

    noi_dung = " ".join(cau_hoi.casefold().split())
    if any(tu in noi_dung for tu in TU_CHU_DE_MOI):
        return cau_hoi, None

    cau_truoc = ngu_canh.get("cau_hoi_truoc")
    if not cau_truoc:
        return cau_hoi, None

    return f"{cau_truoc}. {cau_hoi}", ngu_canh.get("chu_de_truoc")


def sap_xep_theo_chu_de(ket_qua, chu_de):
    if not chu_de or not ket_qua:
        return ket_qua

    da_sap_xep = [
        (faq, diem + (MUC_TANG_CHU_DE if faq["topic"] == chu_de else 0.0))
        for faq, diem in ket_qua
    ]
    return sorted(da_sap_xep, key=lambda cap: cap[1], reverse=True)
