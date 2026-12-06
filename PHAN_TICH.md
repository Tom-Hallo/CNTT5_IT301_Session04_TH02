# PHÂN TÍCH BÀI 2: HỆ THỐNG TÍNH TIẾT KIỆM TÍCH LŨY CỦA TECHCOMBANK

## 1. Phân tích Input / Output & Các bẫy dữ liệu

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Nhập tiền gửi & lãi suất** | Chuỗi tiền (`1.000.000`–`10.000.000.000`), chuỗi lãi suất (`0`–`20`, dùng `.` hoặc `,`) | `Đã lưu: gửi <tiền>, lãi <x.xx>%/năm.` | Sai khoảng hoặc định dạng → `Lỗi: <thông báo>` từ `parse_money` / `parse_rate`, giữ nguyên trạng thái cũ |
| **2. Số dư sau `n` tháng** (`balance_after`) | `principal`, `rate_bp`, `months` (`1–600`) | `Sau <n> tháng: <tiền>` | Chưa nhập chức năng 1 → `Chưa nhập tiền gửi và lãi suất (chức năng 1).`; `months` ngoài `1–600` → `Lỗi: Số tháng phải là số nguyên từ 1 đến 600` |
| **3. Số tháng đạt mục tiêu** (`months_to_reach`) | `principal`, `rate_bp`, `target` (`parse_money`) | `Cần <k> tháng để đạt <tiền>.` | Bẫy 1: lãi 1 tháng bằng `0` → `Lỗi: Số dư không tăng, không bao giờ đạt mục tiêu`; Bẫy 2: quá `600` tháng → `Lỗi: Cần hơn 600 tháng để đạt mục tiêu`; Bẫy 3: `principal >= target` → `0` tháng |
| **4. Bảng số dư cuối mỗi năm** (`yearly_table`) | `principal`, `rate_bp`, `years` (`1–50`) | Các dòng `Năm <i>: <tiền>` | `years` ngoài `1–50` → `Lỗi: Số năm phải là số nguyên từ 1 đến 50` |
| **5. Thoát** | Chọn `5` | `Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo principal = None, rate_bp = None
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → đọc tiền gửi & lãi suất (parse_money, parse_rate); hợp lệ mới cập nhật
      "2", "3", "4" → nếu principal is None thì nhắc nhập chức năng 1; ngược lại gọi hàm đệ quy tương ứng trong try/except ValueError
      "5" → in lời chào tạm biệt và dừng vòng lặp
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Phân tích 3 hàm đệ quy & Lý do chắc chắn dừng

### 2.1. `balance_after(principal, rate_bp, months)`
- **Trường hợp cơ sở:** `months <= 0` → trả về `principal` (không cộng thêm lãi).
- **Bước đệ quy:** Tính `interest = principal * rate_bp // 120000`, gọi `balance_after(principal + interest, rate_bp, months - 1)`.
- **Lý do chắc chắn dừng:** Mỗi lần gọi `months` giảm đúng `1`, chắc chắn chạm `0` sau đúng `months` bước (kể cả khi `rate_bp == 0`).

### 2.2. `months_to_reach(principal, rate_bp, target, months=0)`
- **Trường hợp cơ sở / dừng lỗi:**
  1. `principal >= target` → trả về `months` (đã đạt mục tiêu, kể cả ngay từ tháng `0`).
  2. `months >= MAX_MONTHS` (`600`) → ném `ValueError("Cần hơn 600 tháng để đạt mục tiêu")`.
  3. `interest = principal * rate_bp // 120000 == 0` → ném `ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")`.
- **Bước đệ quy:** Gọi `months_to_reach(principal + interest, rate_bp, target, months + 1)`.
- **Lý do chắc chắn dừng (kể cả khi lãi bằng `0`):** Trước khi gọi đệ quy, hàm kiểm tra `interest == 0` để chặn ngay tình trạng số dư đứng yên (tránh lặp vô hạn khi `rate_bp == 0` hoặc tiền gốc quá nhỏ); đồng thời `months` tăng `1` mỗi bước và bị chặn cứng tại `MAX_MONTHS = 600`.

### 2.3. `yearly_table(principal, rate_bp, years)`
- **Trường hợp cơ sở:** `years <= 0` → trả về `[]`.
- **Bước đệ quy:** Tính `next_balance = balance_after(principal, rate_bp, 12)` rồi trả `[next_balance] + yearly_table(next_balance, rate_bp, years - 1)`.
- **Lý do chắc chắn dừng:** Mỗi bước `years` giảm `1`, chắc chắn dừng sau tối đa `50` bước (mỗi bước gọi `balance_after` sâu `12` tầng → tổng độ sâu stack tối đa chỉ `62` khung).

---

## 3. Độ sâu Call Stack tối đa của `months_to_reach` & Vai trò giới hạn 600 tháng
- Với giới hạn `MAX_MONTHS = 600`, `months_to_reach` gọi từ `months = 0` đến tối đa `months = 600`, tức **tối đa `601` tầng gọi (khung hàm)** trên Call Stack.
- Vì giới hạn độ sâu đệ quy mặc định của CPython là **`1.000` khung**, mức chặn `600` tháng (`601 < 1.000`) đảm bảo hàm luôn dừng an toàn bằng `ValueError` rõ nghĩa thay vì chạy tới tầng 1.000 và văng `RecursionError`.
