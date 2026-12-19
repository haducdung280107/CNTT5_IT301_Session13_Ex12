# Phân tích và thiết kế: lượt dùng mã khuyến mãi

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_code` | `code`: `str`, `max_uses`: `int` | `Đã thêm mã <CODE> (<max_uses> lượt)` | Trùng mã (kể cả khác kiểu chữ/khoảng trắng): `Mã đã tồn tại: <CODE>`; `max_uses < 1` hoặc không phải `int` (trừ `bool`): `Số lượt không hợp lệ: <max_uses>` |
| `use` | `customer`: `str`, `code`: `str` | `Áp dụng <CODE> cho <CUST> (còn <rem> lượt)` | Mã không có: `Mã không tồn tại: <CODE>`; đã dùng mã này: `<CUST> đã dùng mã <CODE>`; hết lượt: `Mã <CODE> đã hết lượt` |
| `remaining` | `code`: `str` | `int` (số lượt còn lại) | Mã không tồn tại: `-1` |

## 2. Chạy tay use của kịch bản

| Lệnh | Lượt còn lại XANH50 | Các cặp (khách, mã) đã dùng | Thông báo |
|---|---|---|---|
| `use("KH001", "XANH50")` | `1` | `{("KH001", "XANH50")}` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` |
| `use("kh001", " xanh50")` | `1` | `{("KH001", "XANH50")}` | `KH001 đã dùng mã XANH50` |
| `use("KH002", "XANH50")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` |
| `use("KH003", "XANH50")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã XANH50 đã hết lượt` |
| `use("KH003", "TET2026")` | `0` | `{("KH001", "XANH50"), ("KH002", "XANH50")}` | `Mã không tồn tại: TET2026` |

## 3. Thiết kế dữ liệu, khóa tuple

- Lưu `remaining_uses: dict[str, int]` để tra số lượt còn lại của mã trong $O(1)$ trung bình.
- Lưu `used_pairs: set[tuple[str, str]]` chứa các cặp `(customer, code)` đã áp dụng thành công để kiểm tra "khách đã dùng mã này chưa" trong $O(1)$ trung bình.
- Cặp `(khách, mã)` dùng `tuple` vì `tuple` bất biến và băm được (`hashable`), nên làm phần tử của `set` được (khác `list`).

## 4. Thứ tự kiểm tra

Thứ tự bắt buộc: (1) mã tồn tại -> (2) khách đã dùng mã chưa -> (3) mã còn lượt không.
Ví dụ: mã `A` có `max_uses = 1`, `KH1` đã dùng `A` (còn `0` lượt). Nếu đổi sang kiểm tra hết lượt trước: `use("KH1", "A")` sẽ báo sai thành `Mã A đã hết lượt` thay vì `KH1 đã dùng mã A` (vi phạm `test_khach_da_dung_bao_truoc_het_luot`).

## 5. Chi phí nếu dùng list

Nếu lưu khách đã dùng bằng `list` cho mỗi mã, mỗi lần kiểm tra `customer in used_list` tốn $O(k)$ (với $k$ là số khách đã dùng mã, lên tới hàng chục nghìn). Trên 100.000 yêu cầu, số phép so sánh có thể lên tới hàng tỷ phép (vài trăm triệu đến hàng tỷ), dễ quá ngân sách thời gian.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add_code("XANH50", 2)` rồi `add_code("xanh50 ", 5)` | `Mã đã tồn tại: XANH50`, còn `2` lượt | `Mã đã tồn tại: XANH50`, còn `2` lượt |
| `add_code("SANBAY", 0)` | `Số lượt không hợp lệ: 0`, `remaining` -> `-1` | `Số lượt không hợp lệ: 0`, `remaining` -> `-1` |
| `KH1` dùng `A` (1 lượt), rồi `kh1` dùng `a` | `KH1 đã dùng mã A` | `KH1 đã dùng mã A` |
| `KH1` dùng `A` và `B` | Cả hai đều `Áp dụng ...` | Cả hai đều `Áp dụng ...` |
| Kịch bản riêng: `A` (2 lượt), `KH1` dùng `A`, `KH2` dùng `A`, `kh1` dùng `a`, `KH3` dùng `A` | `KH1` ok (1), `KH2` ok (0), `KH1` đã dùng, `KH3` hết lượt | Khớp 100% |
| 100.000 lượt của 80.000 khách, `TET` 60.000 lượt | 60.000 lần áp dụng, cuối `KH019999 đã dùng mã TET`, `< 2s` | Khớp 100% |

## 7. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add_code` | $O(1)$ trung bình | $O(1)$ (1 mục trong `dict`) |
| `use` | $O(1)$ trung bình | $O(1)$ (tối đa 1 tuple trong `set`) |
| `remaining` | $O(1)$ trung bình | $O(1)$ |
