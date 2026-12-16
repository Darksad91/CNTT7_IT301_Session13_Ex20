# Phân tích và thiết kế: tra biển số ở cổng bãi xe

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_valid_plate` | `plate` (`str`, đã chuẩn hóa) | `True` (2 số + 1 chữ cái + 4 hoặc 5 số) | Sai định dạng (`""`, `3OA11111`, `30A12`, `30AB12345`...): `False` |
| `add` | `raw` (`str`), `vehicle` (`str`) | `"Đã ghi <BIỂN> -> <MÃ_XE>"` | Sai dạng: `"Biển số không hợp lệ: <BIỂN>"`<br>Trùng biển đã có: `"Biển số đã có: <BIỂN> (<MÃ_XE_CŨ>)"` |
| `find` | `raw` (`str`) | `<MÃ_XE>` (`str`) nếu tìm thấy | Không có trong sổ: `None` |
| `find_similar` | `raw` (`str`) | `list[str]` các biển đã ghi khác đúng 1 ký tự theo `LOOK_ALIKE`, theo thứ tự vị trí | Không khớp hoặc sai từ 2 ký tự trở lên (VD `51F-BB8.12`), hoặc trùng y hệt: `[]` |
| `gate_message` | `raw` (`str`) | `"Mở cổng: <BIỂN> (<MÃ_XE>)"` | Khác đúng 1 ký tự dễ nhầm: `"Kiểm tra lại: <BIỂN> có thể là <BIỂN_ĐÚNG> (<MÃ_XE>)"`<br>Không có & không giống: `"Không có xe: <BIỂN>"` |

## 2. Chạy tay find_similar("30A-123.4S")

Sổ xe mẫu có: `30A12345`, `51F88812`, `30A12346`, `29D55510`. Chuẩn hóa `"30A-123.4S"` thành `"30A1234S"`:

| Vị trí | Ký tự | Ký tự thay (`LOOK_ALIKE`) | Biển sinh ra | Có trong sổ? |
|---|---|---|---|---|
| 0 | `3` | — | — | — |
| 1 | `0` | `D` | `3DA1234S` | Không |
| 2 | `A` | — | — | — |
| 3 | `1` | `I` | `30AI234S` | Không |
| 4 | `2` | `Z` | `30A1Z34S` | Không |
| 5 | `3` | — | — | — |
| 6 | `4` | — | — | — |
| 7 | `S` | `5` | `30A12345` | **Có** (`XE1001`) |

Kết quả trả về: `["30A12345"]`.

## 3. Thiết kế find_similar, số biển sinh ra

- Sau khi chuẩn hóa biển dài `L` ký tự (`L = 7` hoặc `8`), duyệt `idx` từ `0` đến `L - 1`.
- Nếu `plate[idx]` nằm trong `LOOK_ALIKE`, thay đúng ký tự tại `idx` bằng `LOOK_ALIKE[plate[idx]]` để tạo biển ứng viên rồi tra `dict` `_plates` trong `O(1)`.
- Mỗi ký tự trong `LOOK_ALIKE` chỉ có đúng 1 ký tự đối ứng, nên với biển dài `L`, số biển sinh ra **tối đa là `L`** (tối đa 7 hoặc 8 biển, không phụ thuộc số xe trong bãi).

## 4. So với cách duyệt mọi biển

- **Duyệt mọi biển:** Phải so sánh từng ký tự của biển đọc được với tất cả `N` biển đang lưu -> `O(N * L)` cho mỗi xe qua cổng. Với `N = 100.000`, mỗi lượt kiểm tra tốn hàng trăm nghìn phép so sánh.
- **Sinh biến thể + tra `dict`:** Chỉ sinh tối đa `L <= 8` chuỗi rồi tra bảng băm `O(1)` -> tổng cộng `O(L)` cho mỗi xe qua cổng, nhanh hơn hàng chục nghìn lần khi `N` lớn.

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `index.find("30a12345")` | `"XE1001"` | `"XE1001"` |
| `index.add("30a12345", "XE1009")` | `"Biển số đã có: 30A12345 (XE1001)"` | `"Biển số đã có: 30A12345 (XE1001)"` |
| `index.add("3OA-111.11", "X")` | `"Biển số không hợp lệ: ..."` | `"Biển số không hợp lệ: 3OA11111"` |
| `index.find_similar("51F-BB8.12")` | `[]` | `[]` |
| `index.find_similar("290-555.10")` | `["29D55510"]` | `["29D55510"]` |
| `index.gate_message("30A-I23.45")` | `"Kiểm tra lại: 30AI2345 có thể là 30A12345 (XE1001)"` | `"Kiểm tra lại: 30AI2345 có thể là 30A12345 (XE1001)"` |
| `test_100000_bien` (100.000 xe) | Xong trong `<= 3` giây | Đạt (toàn bộ 6 test xong trong `0.85s`) |

## 6. Độ phức tạp

Gọi `N` là số biển trong sổ, `L` là độ dài biển số (`L <= 8`, hằng số):

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `is_valid_plate` | `O(L) = O(1)` | `O(1)` |
| `add` | `O(L) = O(1)` trung bình | `O(L) = O(1)` |
| `find` | `O(L) = O(1)` trung bình | `O(1)` |
| `find_similar` | `O(L^2) = O(1)` (tối đa `L` lần cắt chuỗi & tra `dict`) | `O(L) = O(1)` |
| `gate_message` | `O(1)` trung bình | `O(L) = O(1)` |

## Nghiên cứu mở rộng

Nội dung tìm hiểu (bằng lời của bạn):
Trong bảng băm dùng địa chỉ mở (open addressing, dò tuyến tính), khi hệ số tải `α = số phần tử / sức chứa` tăng cao, các ô đã chiếm chỗ kết thành cụm dài (clustering). Lúc đó mỗi lần thêm hoặc tra cứu phải nhảy qua nhiều ô liên tiếp trước khi gặp khóa cần tìm hoặc ô trống, làm thời gian tra cứu tăng vọt từ `O(1)` lên gần `O(N)`. Thí nghiệm đo trên bảng `capacity = 10.007` với biển số giả lập:

| Thử | Kết quả | Ghi chú |
|---|---|---|
| Hệ số tải 0,5 | TB `1.51` bước dò/lần tra (`5.30 ms` / 5.003 lượt) | Nhanh, ít đụng độ |
| Hệ số tải 0,75 | TB `2.53` bước dò/lần tra (`9.08 ms` / 7.505 lượt) | Vẫn ổn định, cân bằng RAM và tốc độ |
| Hệ số tải 0,9 | TB `5.10` bước dò/lần tra (`18.26 ms` / 9.006 lượt) | Cụm va chạm bắt đầu dài rõ rệt |
| Hệ số tải 0,99 | TB `23.94` bước dò/lần tra (`62.68 ms` / 9.906 lượt) | Hiệu năng tụt mạnh (~16 lần bước dò so với 0,5) |

Phiên bản Python và máy đo: Python 3.15.2, Windows 10 AMD64.

Kết luận gửi nhóm: Không nên để bảng băm đầy quá **0,75** (hoặc ~**0,67** như `dict` của CPython); khi vượt ngưỡng này cần tự động mở rộng (rehash gấp đôi kích thước) để giữ tốc độ tra cứu ở mức `O(1)` ổn định cho cổng bãi xe.

Nguồn đã đọc:

1. Tài liệu Python chính thức — Built-in Types (`dict` / Hashable): https://docs.python.org/3/library/stdtypes.html#mapping-types-dict
2. CPython design notes (`Objects/dictnotes.txt`) về hệ số tải và xử lý va chạm trong bảng băm: https://github.com/python/cpython/blob/main/Objects/dictnotes.txt
