# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng                    | Dữ liệu nhập (kiểu)                                                                                  | Kết quả in ra khi hợp lệ                                                                                                                          | Thông báo trong các bẫy                                                                                                                                                                                                                                                                             |
| ---------------------------- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1 (Xem tóm tắt hai sổ)       | Chọn chức năng `"1"` (`str`)                                                                         | In 2 dòng: `Hệ thống: <n> giao dịch, tổng <tiền>` và `Ngân hàng: <m> giao dịch, tổng <tiền>`.                                                     | **Bẫy 2** (một hoặc cả hai sổ rỗng): hiển thị `0 giao dịch, tổng 0đ` bình thường.                                                                                                                                                                                                                   |
| 2 (Thêm giao dịch)           | Chọn sổ `choice: str` (`"1"` hệ thống, `"2"` ngân hàng); nhập `code_text: str` và `amount_text: str` | Chuẩn hóa mã chữ hoa, thêm vào cuối sổ và in `Đã thêm <MÃ> <tiền>. Sổ có <n> giao dịch.`.                                                         | **Bẫy 3** (sổ giữ nguyên):<br>- Mã sai dạng -> `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`<br>- Mã trùng -> `Lỗi: Mã <MÃ> đã có trong sổ`<br>- Tiền `<= 0`, thập phân, chữ -> `Lỗi: Số tiền phải là số nguyên dương`<br>**Bẫy 5** (chọn sổ khác `"1"`, `"2"`): in `Lựa chọn không hợp lệ.`. |
| 3 (Đối soát)                 | Chọn giải pháp `choice: str` (`"1"` hoặc `"2"`)                                                      | In 3 dòng (mã xếp tăng dần):<br>- `Chỉ có ở hệ thống: ...`<br>- `Chỉ có ở ngân hàng: ...`<br>- `Lệch số tiền: <MÃ> hệ thống <t1>, ngân hàng <t2>` | **Bẫy 1**: Khác thứ tự vẫn khớp đúng 100%.<br>**Bẫy 2**: Nhóm nào không có giao dịch in `(không có)`.<br>**Bẫy 4**: Thứ tự hai sổ gốc giữ nguyên.<br>**Bẫy 5** (chọn khác `"1"`, `"2"`): in `Lựa chọn không hợp lệ.`.                                                                               |
| 4 (Đo so sánh hai giải pháp) | Không cần nhập thêm (chạy trên `SIZES = (1000, 2000, 4000)`)                                         | In bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` kèm tỉ lệ tăng `(x...)` so với mức `n` trước đó.                                              | Không làm thay đổi hai sổ đang làm việc.                                                                                                                                                                                                                                                            |
| Menu chính & Thoát           | Lựa chọn menu `choice: str`                                                                          | Chọn `"1"`..`"4"` thực thi chức năng rồi quay lại menu; chọn `"5"` in `Đã lưu biên bản đối soát. Tạm biệt!` và thoát.                             | **Bẫy 5**: Nhập sai (`"0"`, `"6"`, chữ, rỗng...) in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại.                                                                                                                                                                               |

## 2. Luồng chương trình

```plaintext
BẮT ĐẦU main():
    (system, bank) <- make_books()   // Tạo bản sao 2 sổ mẫu (mỗi sổ 5 giao dịch)

    LẶP VÔ HẠN:
        Hiển thị menu chính (1..5)
        Đọc choice (xóa khoảng trắng hai đầu)

        NẾU choice == "1":
            Gọi summary(system) và summary(bank) -> in số giao dịch và tổng tiền từng sổ.

        NGƯỢC LẠI NẾU choice == "2":
            Đọc lựa chọn sổ ("1" -> system, "2" -> bank; khác -> in "Lựa chọn không hợp lệ." và quay lại menu)
            Đọc code_text, amount_text
            THỬ add_tx(book, code_text, amount_text) -> in "Đã thêm <MÃ> <tiền>. Sổ có <n> giao dịch."
            BẮT ValueError(err) -> in "Lỗi: " + err

        NGƯỢC LẠI NẾU choice == "3":
            Đọc lựa chọn giải pháp ("1" -> reconcile_v1, "2" -> reconcile_v2; khác -> in "Lựa chọn không hợp lệ.")
            Gọi print_result(result) in 3 nhóm sai lệch (rỗng in "(không có)").

        NGƯỢC LẠI NẾU choice == "4":
            Gọi benchmark((1000, 2000, 4000)) đo timeit hai giải pháp -> in bảng ms và tỉ lệ tăng.

        NGƯỢC LẠI NẾU choice == "5":
            In "Đã lưu biên bản đối soát. Tạm biệt!"
            THOÁT VÒNG LẶP

        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
KẾT THÚC
```

## 3. Hai giải pháp đối soát

### Giải pháp 1 (`reconcile_v1` — So khớp tuần tự lồng nhau)

- **Ý tưởng:** Giữ nguyên hai list đầu vào. Với mỗi giao dịch trong `system`, duyệt tuần tự toàn bộ `bank` để tìm mã trùng: nếu thấy thì kiểm tra lệch tiền, nếu đi hết `bank` không thấy thì ghi vào `only_system`. Tương tự, với mỗi giao dịch trong `bank`, duyệt tuần tự `system` để tìm các mã `only_bank`. Cuối cùng sắp xếp tăng dần 3 list kết quả.
- **Minh họa trên dữ liệu mẫu:**
  ```plaintext
  system: [VP1001, 150k]  [VP1002, 2.300k]  [VP1003, 89k]  [VP1005, 560k]  [VP1006, 1.200k]
             |                  |               |              |               |
             v (quét cả bank)   v               v (khác tiền)  v (không thấy)  v
  bank:   [VP1006, 1.200k] [VP1001, 150k] [VP1003, 98k]  [VP1004, 45k]   [VP1002, 2.300k]
                                                              ^ (quét cả system -> không thấy)
  Kết quả:
  - only_system: ['VP1005']
  - only_bank:   ['VP1004']
  - mismatch:    [('VP1003', 89000, 98000)]
  ```
- **Mã giả:**

  ```plaintext
  HÀM reconcile_v1(system, bank):
      only_system <- [], only_bank <- [], mismatch <- []
      CHO mỗi (sys_code, sys_amount) trong system:
          found <- Sai
          CHO mỗi (bank_code, bank_amount) trong bank:
              NẾU bank_code == sys_code THÌ:
                  found <- Đúng
                  NẾU bank_amount != sys_amount THÌ thêm (sys_code, sys_amount, bank_amount) vào mismatch
                  THOÁT vòng lặp trong
          NẾU không found THÌ thêm sys_code vào only_system

      CHO mỗi (bank_code, _) trong bank:
          found <- Sai
          CHO mỗi (sys_code, _) trong system:
              NẾU sys_code == bank_code THÌ:
                  found <- Đúng
                  THOÁT vòng lặp trong
          NẾU không found THÌ thêm bank_code vào only_bank

      Sắp xếp tăng dần only_system, only_bank, mismatch
      TRẢ VỀ (only_system, only_bank, mismatch)
  ```

### Giải pháp 2 (`reconcile_v2` — Tra cứu nhanh bằng `dict`)

- **Ý tưởng:** Đưa hai sổ vào hai từ điển (bảng băm) `sys_map = dict(system)` và `bank_map = dict(bank)` ánh xạ `{mã: số_tiền}` mà không làm thay đổi thứ tự hai list gốc. Nhờ từ điển tra cứu khóa trong thời gian hằng số `O(1)`, ta chỉ cần duyệt `system` một lượt để tìm `only_system` và `mismatch`, duyệt `bank` một lượt để tìm `only_bank`, rồi sắp xếp tăng dần 3 list kết quả.
- **Minh họa trên dữ liệu mẫu:**

  ```plaintext
  sys_map  = {'VP1001': 150000, 'VP1002': 2300000, 'VP1003': 89000, 'VP1005': 560000, 'VP1006': 1200000}
  bank_map = {'VP1006': 1200000, 'VP1001': 150000, 'VP1003': 98000, 'VP1004': 45000, 'VP1002': 2300000}

  Duyệt system (tra trực tiếp bank_map[code] trong O(1)):
  - VP1003: có trong bank_map nhưng 89000 != 98000 -> mismatch += [('VP1003', 89000, 98000)]
  - VP1005: không có trong bank_map -> only_system += ['VP1005']

  Duyệt bank (tra trực tiếp sys_map trong O(1)):
  - VP1004: không có trong sys_map -> only_bank += ['VP1004']
  ```

- **Mã giả:**

  ```plaintext
  HÀM reconcile_v2(system, bank):
      only_system <- [], only_bank <- [], mismatch <- []
      sys_map <- từ điển {mã: số_tiền} từ system
      bank_map <- từ điển {mã: số_tiền} từ bank

      CHO mỗi (sys_code, sys_amount) trong system:
          NẾU sys_code không thuộc bank_map THÌ:
              thêm sys_code vào only_system
          NGƯỢC LẠI NẾU bank_map[sys_code] != sys_amount THÌ:
              thêm (sys_code, sys_amount, bank_map[sys_code]) vào mismatch

      CHO mỗi (bank_code, _) trong bank:
          NẾU bank_code không thuộc sys_map THÌ:
              thêm bank_code vào only_bank

      Sắp xếp tăng dần only_system, only_bank, mismatch
      TRẢ VỀ (only_system, only_bank, mismatch)
  ```

## 4. So sánh

Gọi `n` là tổng số giao dịch của hai sổ và `k` là tổng số giao dịch sai lệch (`k <= n`):

| Tiêu chí              | Giải pháp 1 (`reconcile_v1`)                                                                | Giải pháp 2 (`reconcile_v2`)                                                                                                    |
| --------------------- | ------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Tốc độ (Big-O, số đo) | `O(n^2)` — với `n = 4.000` mất **`299.8 ms`**, `n` gấp đôi thì thời gian tăng **`~4 lần`**. | `O(n + k log k)` (xấu nhất `O(n log n)`) — với `n = 4.000` chỉ mất **`0.7 ms`**, `n` gấp đôi thời gian tăng **`~1.8–1.9 lần`**. |
| Bộ nhớ phụ            | `O(k)` (chỉ lưu 3 list kết quả sai lệch).                                                   | `O(n)` (cấp phát thêm `sys_map` và `bank_map` chứa `n` mục).                                                                    |
| Độ dễ đọc             | Dễ hiểu tư duy trực giác (so từng cặp), nhưng có 2 vòng lặp lồng nhau và biến cờ `found`.   | Rất ngắn gọn, cấu trúc phẳng (không có vòng lặp lồng), dùng phép tra `in dict` tự nhiên trong Python.                           |
| Dễ bảo trì            | Nếu đổi cấu trúc hoặc bổ sung điều kiện lọc dễ bị rối bên trong 2 vòng lặp lồng.            | Tách rõ bước dựng bảng tra cứu và bước đối chiếu, rất dễ mở rộng thêm kiểm tra mới.                                             |
| Phù hợp ngày sale     | **Không phù hợp** (> `100.000` giao dịch ước tính tốn hàng trăm giây, trễ giờ chốt sổ).     | **Rất phù hợp** (`100.000` giao dịch chạy xong trong chưa tới `0,2` giây, đạt dư yêu cầu `< 2` giây).                           |

Phiên bản Python, máy đo: **Python `3.14.5`**, hệ điều hành **Windows 11 (`10.0.26300`)**, CPU **`Intel64 Family 6 Model 186 Stepping 2`**.

| n     | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
| ----- | ---------------- | ---------------- |
| 1.000 | `18.1`           | `0.2`            |
| 2.000 | `72.5 (x4.0)`    | `0.4 (x1.8)`     |
| 4.000 | `299.8 (x4.1)`   | `0.7 (x1.9)`     |

**Lựa chọn và lý do:**
Chọn **Giải pháp 2 (`reconcile_v2`)** cho quy trình đối soát ngày sale của VNPAY. Dữ liệu thực đo chứng minh khi `n` tăng gấp đôi, Giải pháp 1 tăng thời gian gấp **~4 lần** (`O(n^2)`), còn Giải pháp 2 chỉ tăng dưới **2 lần** (`0.7 ms` ở `4.000` giao dịch, nhanh hơn **~428 lần** so với Giải pháp 1) và dễ dàng xử lý vượt mức `100.000` giao dịch dưới `2` giây mà vẫn giữ nguyên hai sổ kiểm toán.
