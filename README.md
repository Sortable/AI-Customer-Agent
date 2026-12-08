# Trợ lý hành lý

Ứng dụng Streamlit hỗ trợ khách tra cứu chính sách hành lý của Vietnam Airlines bằng tiếng Việt. Khi tìm được FAQ phù hợp, ứng dụng hiển thị câu trả lời và đường dẫn nguồn. Khi khách cần nhân viên kiểm tra một trường hợp cụ thể, ứng dụng tạo phiếu hỗ trợ và trả mã phiếu.

## Môi trường

Dự án được phát triển trên Windows với Python 3.14.7. Phiên bản chạy trên web dùng mô hình `intfloat/multilingual-e5-small` trên CPU và FAISS để tìm FAQ. Lần chạy mô hình đầu tiên cần kết nối Internet để tải dữ liệu mô hình. Ứng dụng chính không yêu cầu OpenAI API key.

## Cài đặt và chạy

Cài [Ollama cho Windows](https://ollama.com/download/windows) và mở ứng dụng Ollama. Trong PowerShell, tải mô hình ở lần cài đầu tiên:

```powershell
ollama pull qwen2.5:3b
ollama list
```

Khi danh sách hiện `qwen2.5:3b`, giữ Ollama đang chạy rồi tiếp tục các lệnh Python bên dưới.

Mở PowerShell tại thư mục chứa `app.py`, sau đó chạy lần lượt:

```powershell
$env:PYTHONUTF8 = "1"
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe import_data.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Dòng `PYTHONUTF8` giúp các lệnh trên không lỗi mã hóa tiếng Việt khi đường dẫn thư mục hoặc màn hình console dùng bảng mã không phải UTF-8.

Mở địa chỉ `Local URL` hiện trong terminal. Giữ terminal đang chạy trong lúc sử dụng ứng dụng.

## Dữ liệu

File `data/faq_raw.csv` chứa chủ đề, câu hỏi, câu trả lời và URL của trang chính sách Vietnam Airlines tương ứng. Script `import_data.py` dùng Pandas để chuẩn hóa văn bản, lọc dòng thiếu thông tin, loại câu hỏi trùng và nhập FAQ vào SQLite.

Tệp `data/tailieu/hanhly.pdf` là bản lưu của trang [Quy định về trọng lượng và kích thước hành lý ký gửi của Vietnam Airlines](https://www.vietnamairlines.com/go/vi/help-desk/common-topics/Baggage/checked-baggage-regulations). Nếu cần tạo lại tệp, mở trang nguồn, nhấn Ctrl + P, chọn lưu thành PDF và đặt đúng đường dẫn trên.

Ở chế độ **Tra cứu tài liệu PDF**, ứng dụng đọc văn bản theo trang, chia thành các đoạn và dùng FAISS để tìm đoạn gần nghĩa với câu hỏi. Khi trả lời được, ứng dụng hiển thị câu trích từ tài liệu, tên tệp, số trang và liên kết nguồn. Khi tài liệu thiếu thông tin, ứng dụng tạo phiếu để nhân viên xử lý.

Dữ liệu được lưu tại `data/support.db`. Bảng `faq` lưu kiến thức của bot, bảng `interaction` lưu từng lượt hỏi và bảng `ticket` lưu các phiếu chuyển nhân viên.

## Chức năng

- Hỏi đáp: tra cứu chính sách, hiểu câu hỏi nối tiếp theo ngữ cảnh, hiển thị FAQ khớp kèm mức khớp, xem nguồn hoặc yêu cầu nhân viên hỗ trợ.
- Quản lý FAQ: thêm, xem, sửa, xóa và tìm kiếm câu hỏi.
- Phiếu hỗ trợ: xem câu hỏi của khách và cập nhật trạng thái xử lý.
- Thống kê: xem lượt hỏi theo ngày, các chủ đề bot đã trả lời và số phiếu đang chờ.

## Đăng nhập và phân quyền

Mọi người dùng đều đăng nhập trước khi dùng ứng dụng. Có ba vai trò:

- `khach` — khách hàng: Trang chủ, Hỏi đáp, Tra cứu hành lý.
- `nhan_vien` — nhân viên hỗ trợ: các trang của khách và thêm Phiếu hỗ trợ.
- `quan_tri` — quản trị viên: toàn quyền, gồm Quản lý FAQ, Thống kê và Quản lý tài khoản.

Lần chạy đầu tiên hệ thống tự tạo ba tài khoản mặc định (nên đổi mật khẩu ngay sau khi đăng nhập):

| Tên đăng nhập | Mật khẩu | Vai trò |
| --- | --- | --- |
| `admin` | `admin123` | Quản trị |
| `nhanvien` | `nhanvien123` | Nhân viên |
| `khach` | `khach123` | Khách |

Mật khẩu được băm bằng PBKDF2-HMAC-SHA256 kèm muối ngẫu nhiên và lưu tại bảng `users` trong `data/support.db`. Quản trị viên dùng trang **Quản lý tài khoản** để thêm, đổi vai trò, đặt lại mật khẩu và xóa tài khoản.

## Kiểm tra nhanh

Trong mục Hỏi đáp, chọn “Tra cứu chính sách hành lý” cho cả hai câu:

1. “Tôi muốn gửi dụng cụ thể thao thì phải liên hệ ở đâu và báo trước bao lâu?” — ứng dụng cần hiển thị FAQ về thủ tục và nguồn chính sách.
2. “Tôi đã đăng ký gửi dụng cụ thể thao cho chuyến bay của mình rồi. Yêu cầu của tôi đã được duyệt chưa?” — ứng dụng cần trả mã phiếu. Mở mục Phiếu hỗ trợ để đối chiếu mã và nội dung.

Để so sánh các phương pháp tìm kiếm trên một bộ câu hỏi có đáp án, chạy:

```powershell
.\.venv\Scripts\python.exe danhgia.py kichthuoc.csv
```

Kết quả từng câu được ghi vào `data/ketqua/ketqua-kichthuoc.csv`. Trong các bộ kiểm thử, nhãn `0` biểu thị chuyển nhân viên, các nhãn dương là ID của FAQ mong đợi.
## Giao diện và công cụ C++

Trong Hỏi đáp, mở **Tính tổng kích thước vali**, nhập ba chiều theo cm. HTML và CSS trình bày biểu mẫu; JavaScript cộng số ngay trên trình duyệt. Ví dụ 70, 50, 38 cho tổng 158 cm. Kết quả là phép đo, việc áp dụng chính sách được tra qua FAQ.

Trong PowerShell ở thư mục chứa app.py, biên dịch một lần với MinGW g++:

```powershell
g++ -std=c++17 -O2 -static congcu/cham.cpp -o congcu/cham.exe
```

Vào **Thống kê → So sánh kết quả kiểm thử bằng C++**, chọn bảng CSV rồi nhấn **Chấm kết quả**. Python đọc CSV bằng Pandas và gửi từng cặp nhãn kỳ vọng, dự đoán qua đầu vào chuẩn. C++ đếm số đúng và số lần trả lời khi đáng lẽ cần chuyển nhân viên. Có thể chạy web trước khi biên dịch.
