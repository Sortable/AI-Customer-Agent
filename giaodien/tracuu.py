from pathlib import Path

import streamlit as st


def tracuu():
    thumuc = Path(__file__).resolve().parent
    st.html(thumuc / "assets" / "tailwind.css")

    st.title("Tra cứu hành lý")
    st.write("Chọn chủ đề để mở hướng dẫn chính thức của Vietnam Airlines.")

    trangchu = "https://www.vietnamairlines.com"
    lienket = [
        (
            "Hành lý xách tay",
            "Xem quy định về hành lý mang lên khoang.",
            "/vn/vi/help-desk/common-topics/Baggage/hand-baggage-regulations",
        ),
        (
            "Hành lý ký gửi",
            "Tra cứu kích thước và trọng lượng của kiện hành lý.",
            "/go/vi/help-desk/common-topics/Baggage/checked-baggage-regulations",
        ),
        (
            "Dụng cụ thể thao",
            "Xem hướng dẫn đăng ký vận chuyển dụng cụ thể thao.",
            "/at/vi/help-desk/common-topics/Baggage/sport-equipments",
        ),
        (
            "Hành lý thất lạc hoặc hư hỏng",
            "Tìm hướng dẫn liên hệ và gửi yêu cầu tới hãng.",
            "/vn/vi/help-desk/common-topics/Baggage/baggage-claim",
        ),
    ]

    cacthe = []

    for ten, mota, duongdan in lienket:
        cacthe.append(f"""
            <a href="{trangchu}{duongdan}" target="_blank" rel="noopener noreferrer"
               class="block rounded-xl border border-solid border-teal-200 bg-white
                      p-5 no-underline hover:bg-teal-50
                      focus-visible:outline-2 focus-visible:outline-teal-700">
                <strong class="block text-lg text-teal-900">{ten} ↗</strong>
                <span class="mt-2 block text-sm text-slate-700">{mota}</span>
            </a>
        """)

    st.html(
        '<nav aria-label="Chính sách hành lý" '
        'class="grid grid-cols-1 gap-4 sm:grid-cols-2">'
        + "".join(cacthe)
        + "</nav>"
    )