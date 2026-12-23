# Phân tích lỗi: báo cáo số phép so sánh

## 1. Chạy tay merge_dem hiện tại

Chạy tay `merge_dem([10, 14, 29], [13, 37])` trên mã nguồn ban đầu (`dem += 1` nằm trong nhánh `if`):

| Vòng | Cặp so sánh | Nhánh | dem sau vòng |
| --- | --- | --- | --- |
| 1 | `10 <= 13` (Đúng) | `if` (lấy `10` bên trái) | 1 |
| 2 | `14 <= 13` (Sai) | `else` (lấy `13` bên phải) | 1 (không tăng) |
| 3 | `14 <= 37` (Đúng) | `if` (lấy `14` bên trái) | 2 |
| 4 | `29 <= 37` (Đúng) | `if` (lấy `29` bên trái) | 3 |

Kết thúc vòng `while` vì `i == 3 == len(left)`; phần tử `[37]` còn lại được nối đuôi (không tính).

- Hàm hiện tại trả về: `3` (`([10, 13, 14, 29, 37], 3)`).
- Số phép so sánh thực tế: `4`.

## 2. Lỗi đặt bộ đếm

- Dòng làm số đếm bị thiếu: dòng `dem += 1` (dòng 9 trong mã cũ) đặt **bên trong** nhánh `if left[i] <= right[j]:`.
- Phép so sánh bị bỏ sót: mọi lần so sánh mà điều kiện sai (`left[i] > right[j]`, chương trình chạy nhánh `else` lấy phần tử bên phải) đều không được cộng vào `dem`.
- Cách sửa (chỉ cần 1 dòng): di chuyển `dem += 1` lên **ngay trước** câu lệnh `if left[i] <= right[j]:` ở đầu vòng `while` để luôn tăng 1 trước khi rẽ nhánh dù sau đó chọn `if` hay `else`.

## 3. Cây chia 5 chuyến và các lần trộn bị bỏ sót

Dữ liệu ban đầu: `[290, 250, 310, 250, 275]` (`mid = len(a) // 2`):

```text
[290, 250, 310, 250, 275]   <-- trộn [250, 290] với [250, 275, 310]: 4 phép so sánh
├── Trái: [290, 250]        <-- trộn [290] với [250]: 1 phép so sánh
│   ├── [290] (cơ sở: 0)
│   └── [250] (cơ sở: 0)
└── Phải: [310, 250, 275]   <-- trộn [310] với [250, 275]: 2 phép so sánh  [BỊ BỎ SÓT]
    ├── [310] (cơ sở: 0)
    └── Phải: [250, 275]    <-- trộn [250] với [275]: 1 phép so sánh       [BỊ BỎ SÓT]
        ├── [250] (cơ sở: 0)
        └── [275] (cơ sở: 0)
```

Chi tiết từng lần trộn đúng:

1. Trộn `[290]` và `[250]` → `[250, 290]`: so `290 <= 250` (Sai) → **1** phép so sánh (mã cũ vẫn cộng vào tổng nhưng `merge_dem` trả `0` do lỗi ở câu 2).
2. Trộn `[250]` và `[275]` → `[250, 275]`: so `250 <= 275` (Đúng) → **1** phép so sánh (**bị bỏ sót** vì thuộc nửa phải).
3. Trộn `[310]` và `[250, 275]` → `[250, 275, 310]`: so `310 <= 250` (Sai), `310 <= 275` (Sai) → **2** phép so sánh (**bị bỏ sót** vì thuộc nửa phải).
4. Trộn `[250, 290]` và `[250, 275, 310]` → `[250, 250, 275, 290, 310]`: so `250 <= 250` (Đúng), `290 <= 250` (Sai), `290 <= 275` (Sai), `290 <= 310` (Đúng) → **4** phép so sánh (mã cũ chỉ đếm được `2`).

Vì vậy mã cũ chỉ in `0 + 2 = 2` thay vì `8`.

## 4. Lỗi cộng số đếm

- Dòng gây lỗi trong `merge_sort_dem`: `return merged, dem_left + dem_merge` (dòng 28 trong mã cũ) đã bỏ sót biến `dem_right`.
- Khi bỏ qua `dem_right` ở mọi lần gọi đệ quy, chỉ còn các lần trộn **dọc theo nhánh ngoài cùng bên trái** của cây (cỡ `n`, `n/2`, `n/4`, ..., `2`) được cộng dồn lại.
- Tổng các kích thước dọc một nhánh là cấp số nhân: `n + n/2 + n/4 + ... ≈ 2n`. Kết hợp với lỗi chỉ đếm nhánh `if` (mất khoảng một nửa số phép so sánh trong mỗi lần trộn), số đếm cuối cùng chỉ còn khoảng **cỡ `n`** (988 khi `n = 1.000`; 1.987 khi `n = 2.000`; 3.987 khi `n = 4.000`).
- Do tổng tỉ lệ tuyến tính với `n` (`O(n)`), khi `n` gấp đôi thì số đếm chỉ gấp xấp xỉ **2,01 lần**, thay vì khoảng **2,2 lần** của `O(n log n)`.

## 5. Số đếm sau khi sửa

Tổng hợp từ cây chia 5 chuyến ở mục 3:

`1` (trộn `[290]` & `[250]`) + `1` (trộn `[250]` & `[275]`) + `2` (trộn `[310]` & `[250, 275]`) + `4` (trộn `[250, 290]` & `[250, 275, 310]`) = **8** phép so sánh.

Đối chiếu với kết quả chạy `python dem_so_sanh.py` sau khi sửa:

`5 chuyến: ([250, 250, 275, 290, 310], 8)` → khớp hoàn toàn.

## 6. Trần số tầng × n

Với `n = 4.000`:

- Số lần chia đôi từ `4.000` xuống `1`: `4000 → 2000 → 1000 → 500 → 250 → 125 → 62 → 31 → 15 → 7 → 3 → 1`, gồm **12 tầng** (vì `2^11 = 2.048 < 4.000 ≤ 4.096 = 2^12`).
- Trần lý thuyết `số tầng × n = 12 × 4.000 = 48.000`.
- Số đếm thật sau khi sửa: **42.768**.
- Khoảng cách dưới trần: `48.000 - 42.768 = 5.232` phép so sánh (số đếm thật chiếm khoảng `89,1%` trần).

## 7. Vì sao không tính phần nối đuôi

- Hai dòng `result.extend(left[i:])` và `result.extend(right[j:])` chỉ sao chép trực tiếp các phần tử còn lại của một bên đã hết điều kiện so sánh (và các phần tử này đã được sắp xếp sẵn), **không có bất kỳ phép so sánh nào giữa hai phần tử dữ liệu** xảy ra, nên không được tính.
- Nếu tính mỗi phần tử được nối đuôi là 1 lượt, trên 5 chuyến `[290, 250, 310, 250, 275]`:
  - Trộn `[290]` & `[250]`: nối đuôi `[290]` (1 phần tử).
  - Trộn `[250]` & `[275]`: nối đuôi `[275]` (1 phần tử).
  - Trộn `[310]` & `[250, 275]`: nối đuôi `[310]` (1 phần tử).
  - Trộn `[250, 290]` & `[250, 275, 310]`: nối đuôi `[310]` (1 phần tử).
  - Tổng cộng có **4** phần tử nối đuôi → số đếm bị đội lên thành `8 + 4 = 12`.

## 8. Bộ dữ liệu thử

| Trường hợp | Dữ liệu | Số đếm mong đợi | Kết quả sau khi sửa |
| --- | --- | --- | --- |
| Một bên rỗng | `merge_dem([], [1, 2, 3])` | 0 | `([1, 2, 3], 0)` |
| Bên trái hết trước | `merge_dem([10, 20], [25, 30, 35])` | 2 | `([10, 20, 25, 30, 35], 2)` |
| Bên phải hết trước | `merge_dem([10, 20, 30], [5, 15])` | 3 | `([5, 10, 15, 20, 30], 3)` |
| Có phần tử bằng nhau | `merge_dem([250, 290], [250, 275, 310])` | 4 | `([250, 250, 275, 290, 310], 4)` |
