import streamlit as st


def hien_thi_cong_dong():
    st.title("Cộng đồng")

    st.markdown(
        "Nơi chia sẻ cách dùng trợ lý và cập nhật về chính sách hành lý "
        "của Vietnam Airlines."
    )

    cot1, cot2, cot3 = st.columns(3, gap="medium")

    with cot1:
        st.markdown("#### 📘 Hướng dẫn sử dụng")
        st.write(
            "Dùng trang **Hỏi đáp** để đặt câu hỏi hoặc nhờ nhân viên hỗ trợ."
        )
        st.write(
            "Dùng trang **Tra cứu hành lý** để xem quy định theo từng chủ đề."
        )

    with cot2:
        st.markdown("#### 💬 Góp ý & trao đổi")
        st.write(
            "Mọi góp ý giúp trợ lý trả lời tốt hơn đều được ghi nhận."
        )
        st.write(
            "Quản trị viên có thể cập nhật kho FAQ từ trang **Quản lý FAQ**."
        )

    with cot3:
        st.markdown("#### 📞 Liên hệ hỗ trợ")
        st.write(
            "Cần nhân viên kiểm tra một trường hợp cụ thể? Mở **Hỏi đáp** "
            "và chọn “Nhờ nhân viên hỗ trợ”."
        )
        st.write("Bạn sẽ nhận được mã phiếu để theo dõi trạng thái.")
