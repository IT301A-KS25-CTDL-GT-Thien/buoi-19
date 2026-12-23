# Phân tích lỗi: gộp lịch nhiều bến

## 1. Chạy tay mã hiện tại với ba bến

Với `schedules = [mien_dong, mien_tay, an_suong]` (`len(schedules) == 3`):

- Trước vòng lặp: `result = schedules[0] = ["05:30", "09:15", "22:00"]`.
- Phạm vi vòng lặp: `range(1, 3 - 1)` = `range(1, 2)` → chỉ chạy đúng **1** vòng với `k = 1`.

| k | Hai list đem trộn | result sau vòng |
| --- | --- | --- |
| 1 | `["05:30", "09:15", "22:00"]` và `["06:00", "13:00"]` | `["05:30", "06:00", "09:15", "13:00", "22:00"]` |

- Bến không bao giờ được trộn: **An Sương** (`schedules[2] = ["07:00", "10:30", "23:00"]`).
- Lý do: hàm `range(1, len(schedules) - 1)` bỏ mất chỉ số cuối cùng `len(schedules) - 1`, nên bến cuối danh sách luôn bị bỏ qua (lỗi off-by-one).

## 2. Các giá trị k theo số bến

Với `range(1, len(schedules) - 1)`:

- **1 bến** (`len == 1`): `range(1, 0)` → rỗng (không có giá trị `k` nào, vòng lặp chạy 0 lần).
- **2 bến** (`len == 2`): `range(1, 1)` → rỗng (không chạy, bỏ sót bến thứ 2 `schedules[1]`).
- **3 bến** (`len == 3`): `range(1, 2)` → `k = 1` (bỏ sót bến thứ 3 `schedules[2]`).
- **4 bến** (`len == 4`): `range(1, 3)` → `k = 1, 2` (bỏ sót bến thứ 4 `schedules[3]`).

## 3. Lỗi làm đổi lịch gốc

- Khi chỉ có **1 bến**, vòng lặp không chạy lần nào. Hàm trả về trực tiếp `result` từ dòng `result = schedules[0]`.
- Trong Python, phép gán `result = schedules[0]` **không tạo bản sao** mà chỉ tạo thêm một tên biến cùng trỏ tới đúng object list `only` gốc. Do đó khi bảng điện tử gọi `board.append("21:00")`, list `only` cũng bị thêm `"21:00"`.
- Khi có từ **2 bến trở lên** (sau khi sửa vòng lặp), `merge(result, schedules[k])` luôn tạo và trả về một **list mới** rồi gán lại cho `result`, nên list trả về không còn dùng chung bộ nhớ với bất kỳ bến gốc nào.

## 4. Lỗi ngày nghỉ lễ và giá trị khởi đầu đúng

- Dòng gây `IndexError` khi `schedules = []`: `result = schedules[0]` (dòng 20 trong mã cũ), vì truy cập phần tử chỉ số `0` của list rỗng.
- Giá trị khởi đầu đúng để cả ba lỗi cùng biến mất:
  ```python
  result = []
  for schedule in schedules:
      result = merge(result, schedule)
  return result
  ```
- Giải thích:
  1. **Ngày nghỉ lễ (`[]`)**: không truy cập `schedules[0]`, vòng lặp chạy 0 lần và trả về list mới `[]` (không còn `IndexError`).
  2. **Chỉ một bến (`[only]`)**: vòng lặp gọi `merge([], only)`, trả về **list mới** có cùng phần tử với `only`; sửa `board` không ảnh hưởng đến `only`.
  3. **Nhiều bến**: duyệt qua **mọi** phần tử trong `schedules` từ đầu đến cuối, không bỏ sót bến cuối cùng.

## 5. Các lần gọi merge sau khi sửa

Với ba bến `mien_dong = ["05:30", "09:15", "22:00"]`, `mien_tay = ["06:00", "13:00"]`, `an_suong = ["07:00", "10:30", "23:00"]`:

1. `merge([], ["05:30", "09:15", "22:00"])` → `["05:30", "09:15", "22:00"]`: **0** phép so sánh (một bên rỗng, không vào vòng `while`).
2. `merge(["05:30", "09:15", "22:00"], ["06:00", "13:00"])` → `["05:30", "06:00", "09:15", "13:00", "22:00"]`: **4** phép so sánh (`05:30<=06:00`, `09:15<=06:00`, `09:15<=13:00`, `22:00<=13:00`; nối đuôi `22:00`).
3. `merge(["05:30", "06:00", "09:15", "13:00", "22:00"], ["07:00", "10:30", "23:00"])` → `["05:30", "06:00", "07:00", "09:15", "10:30", "13:00", "22:00", "23:00"]`: **7** phép so sánh (`05:30<=07:00`, `06:00<=07:00`, `09:15<=07:00`, `09:15<=10:30`, `13:00<=10:30`, `13:00<=23:00`, `22:00<=23:00`; nối đuôi `23:00`).

Tổng cộng: `0 + 4 + 7 = 11` phép so sánh.

## 6. Số phép so sánh của trộn lần lượt

Với `k` bến (`k >= 1`), mỗi bến có `m` chuyến (`m >= 1`). Khi trộn hai list độ dài `a` và `b` (cả hai dương), số phép so sánh nhiều nhất là `a + b - 1`:

- Lần 1 (`[]` với bến 1): `0` phép so sánh.
- Lần 2 (cỡ `m` với cỡ `m`): nhiều nhất `2m - 1`.
- Lần 3 (cỡ `2m` với cỡ `m`): nhiều nhất `3m - 1`.
- ...
- Lần `k` (cỡ `(k - 1)m` với cỡ `m`): nhiều nhất `km - 1`.

Tổng nhiều nhất:

$$\sum_{t=2}^{k} (tm - 1) = m \cdot \left(\frac{k(k+1)}{2} - 1\right) - (k - 1) = \frac{m(k-1)(k+2)}{2} - (k-1) \approx \frac{k^2 m}{2} = O(k^2 m)$$

Tính cụ thể:

- Với `k = 3, m = 50`:
  `(50 × 2 × 5) / 2 - 2 = 250 - 2 = 248` phép so sánh (gồm `99 + 149`).
- Với `k = 30, m = 50`:
  `(50 × 29 × 32) / 2 - 29 = 23.200 - 29 = 23.171` phép so sánh.

## 7. So với nối rồi Merge sort

Đặt tổng số chuyến là `N = k × m`.

- Bước nối mọi list: `O(N) = O(km)`.
- Bước Merge sort trên `N` phần tử: `O(N log N) = O(km log(km))`.
- Tổng độ phức tạp: **`O(km log(km))`**.

Khi nào cách nối rồi Merge sort tốt hơn trộn lần lượt?

- Khi **số bến `k` lớn** (lớn hơn đáng kể so với `log(km)`), vì trộn lần lượt tăng theo `k²` còn Merge sort chỉ tăng theo `k log(km)`.
- Ví dụ với `k = 30, m = 50` (`N = 1.500`), trộn lần lượt có thể tốn tới **23.171** phép so sánh, trong khi Merge sort trên 1.500 phần tử chỉ cần tối đa khoảng `1.500 × ⌈log₂(1.500)⌉ = 1.500 × 11 = 16.500` phép so sánh (thực tế còn thấp hơn). Ngược lại, khi `k` nhỏ (2–3 bến), trộn lần lượt đơn giản và tận dụng được thứ tự sẵn có của từng bến.

## 8. Bộ dữ liệu thử

| Trường hợp | Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
| --- | --- | --- | --- |
| Không bến | `merge_all([])` | `[]` | `[]` |
| Một bến | `merge_all([["08:00", "20:00"]])` | `["08:00", "20:00"]` (list mới) | `["08:00", "20:00"]` |
| Hai bến | `merge_all([["06:00", "13:00"], ["05:30", "09:15"]])` | `["05:30", "06:00", "09:15", "13:00"]` | `["05:30", "06:00", "09:15", "13:00"]` |
| Có bến rỗng ở giữa | `merge_all([["05:30", "22:00"], [], ["06:00", "13:00"]])` | `["05:30", "06:00", "13:00", "22:00"]` | `["05:30", "06:00", "13:00", "22:00"]` |
