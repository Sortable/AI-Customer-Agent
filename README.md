# Trợ lý hành lý

Ứng dụng Streamlit hỗ trợ khách tra cứu chính sách hành lý của Vietnam Airlines bằng tiếng Việt. Khi tìm được FAQ phù hợp, ứng dụng hiển thị câu trả lời và đường dẫn nguồn. Khi khách cần nhân viên kiểm tra một trường hợp cụ thể, ứng dụng tạo phiếu hỗ trợ và trả mã phiếu.

## Môi trường

Dự án được phát triển trên Windows với Python 3.14.7. Phiên bản chạy trên web dùng mô hình `intfloat/multilingual-e5-small` trên CPU và FAISS để tìm FAQ. Lần chạy mô hình đầu tiên cần kết nối Internet để tải dữ liệu mô hình. Ứng dụng chính không yêu cầu OpenAI API key.

## Cài đặt và chạy

Mở PowerShell tại thư mục chứa `app.py`, sau đó chạy lần lượt:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe import_data.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Mở địa chỉ `Local URL` hiện trong terminal. Giữ terminal đang chạy trong lúc sử dụng ứng dụng.

## Dữ liệu

File `data/faq_raw.csv` chứa chủ đề, câu hỏi, câu trả lời và URL của trang chính sách Vietnam Airlines tương ứng. Script `import_data.py` dùng Pandas để chuẩn hóa văn bản, lọc dòng thiếu thông tin, loại câu hỏi trùng và nhập FAQ vào SQLite.

Dữ liệu được lưu tại `data/support.db`. Bảng `faq` lưu kiến thức của bot, bảng `interaction` lưu từng lượt hỏi và bảng `ticket` lưu các phiếu chuyển nhân viên.

## Chức năng

- Hỏi đáp: tra cứu chính sách, xem nguồn hoặc yêu cầu nhân viên hỗ trợ.
- Quản lý FAQ: thêm, xem, sửa, xóa và tìm kiếm câu hỏi.
- Phiếu hỗ trợ: xem câu hỏi của khách và cập nhật trạng thái xử lý.
- Thống kê: xem lượt hỏi theo ngày, các chủ đề bot đã trả lời và số phiếu đang chờ.

## Kiểm tra nhanh

Trong mục Hỏi đáp, chọn “Tra cứu chính sách hành lý” cho cả hai câu:

1. “Tôi muốn gửi dụng cụ thể thao thì phải liên hệ ở đâu và báo trước bao lâu?” — ứng dụng cần hiển thị FAQ về thủ tục và nguồn chính sách.
2. “Tôi đã đăng ký gửi dụng cụ thể thao cho chuyến bay của mình rồi. Yêu cầu của tôi đã được duyệt chưa?” — ứng dụng cần trả mã phiếu. Mở mục Phiếu hỗ trợ để đối chiếu mã và nội dung.

Để so sánh các phương pháp tìm kiếm trên một bộ câu hỏi có đáp án, chạy:

```powershell
.\.venv\Scripts\python.exe danhgia.py kichthuoc.csv
```

Kết quả từng câu được ghi vào `data/ketqua-kichthuoc.csv`. Trong các bộ kiểm thử, nhãn `0` biểu thị chuyển nhân viên, các nhãn dương là ID của FAQ mong đợi.