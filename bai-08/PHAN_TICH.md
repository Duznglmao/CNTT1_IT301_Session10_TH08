# Phân tích và thiết kế: công thức khuyến mãi Haravan

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `eval_v1(text, price)`, `eval_v2(text, price)` | `text` chuỗi công thức hậu tố các phần cách nhau bằng khoảng trắng (số nguyên không âm, `gia`, toán tử `+ - * /`), `price` số nguyên giá gốc | Số nguyên là giá trị công thức: `gia 90 * 100 /` với 250.000 → 225.000; thứ tự toán hạng đúng kiểu `5 3 -` → 2, `10 3 /` → 3 | Thiếu/thừa toán hạng (`gia +`, `1 2`, `+`, công thức trống), phần lạ (`%`, `-5`), toán tử đứng sai chỗ → `ValueError("Biểu thức không hợp lệ")`; chia cho 0 xét theo thứ tự tính (`gia 0 /`, `1 0 / +`) → `ValueError("Không chia được cho 0")`; `1 + 0 /` báo không hợp lệ trước khi tới phép chia |
| 1. Xem giá khuyến mãi — `promo_prices(shop)` | — | `Công thức: <công thức>` rồi từng dòng `SPxx \| tên \| giá gốcđ -> giá khuyến mãiđ` | Công thức ban đầu là `gia` nên giá không đổi; giá sau khuyến mãi có thể âm nếu công thức đang là `gia` không |
| 2. Đổi công thức — `set_formula(shop, text)` | `text` chuỗi công thức (bỏ khoảng trắng thừa) | `Đã áp dụng: <công thức đã chuẩn hóa>`; công thức được lưu vào `shop.formula` | Công thức lỗi cú pháp/chia 0 → `Lỗi: <lỗi của eval_v2>`; sản phẩm đầu tiên bị âm → `Lỗi: Giá sau khuyến mãi của SPxx bị âm`; mọi trường hợp lỗi đều giữ công thức cũ |
| 3. Thử công thức với một giá | Menu phụ chọn 1 (giải pháp 1) hoặc 2 (giải pháp 2), rồi chuỗi công thức, rồi giá gốc | `Kết quả: <số>đ`, ví dụ `gia 3 + 2 * 1 - 4 /` với 1000 → `Kết quả: 501đ` | Lựa chọn khác 1/2 → `Lựa chọn không hợp lệ.` và về menu chính; công thức lỗi → `Lỗi: Biểu thức không hợp lệ` / `Lỗi: Không chia được cho 0`; giá không phải số → `Lỗi: Giá phải là số nguyên không âm` |
| 4. Đo so sánh hai giải pháp — `benchmark(sizes)` | — (n = 1.000, 2.000, 4.000 toán tử) | Dòng tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` rồi từng dòng `n \| ms \| ms` | — |
| 5. Thoát | — | `Đã lưu công thức. Tạm biệt!` | Menu chính nhập khác 1–5 → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. `shop = Shop()` — 3 sản phẩm, công thức ban đầu `gia`.
2. Lặp: in menu chính, đọc **một** dòng lựa chọn, `match`:
   - `"1"`: in công thức hiện tại, rồi từng dòng sản phẩm với giá gốc và giá khuyến mãi từ `promo_prices`.
   - `"2"`: đọc công thức, gọi `set_formula`; `ValueError` → `Lỗi: ...` và giữ công thức cũ; hợp lệ → `Đã áp dụng: ...`.
   - `"3"`: in menu phụ 1/2, đọc **một** dòng; khác 1/2 → `Lựa chọn không hợp lệ.`, về menu chính; đọc công thức và giá; giá không phải chữ số → `Lỗi: Giá phải là số nguyên không âm`; gọi `eval_v1` hoặc `eval_v2`, lỗi in `Lỗi: ...`, hợp lệ in `Kết quả: <số>đ`.
   - `"4"`: in tiêu đề, gọi `benchmark((1000, 2000, 4000))`, in mỗi dòng một bộ ba số đo.
   - `"5"`: in lời tạm biệt, `return`.
   - Khác: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
3. Mọi thao tác sai chỉ in `Lỗi: ...`, không dừng chương trình.

## 3. Hai giải pháp

### Giải pháp 1

Ý tưởng: bám sát bản đầu tiên của đề — tách công thức thành danh sách phần, lặp lại việc tìm toán tử đầu tiên từ trái sang, lấy hai phần đứng ngay trước nó làm hai toán hạng, tính bằng `apply` rồi ghép kết quả vào đúng chỗ đó và xóa ba phần cũ. Nếu không tìm thấy toán tử mà còn nhiều hơn một phần, hoặc toán tử đứng ở vị trí đầu/cuối không đủ hai toán hạng trước nó thì báo không hợp lệ. Mỗi vòng phải quét lại danh sách và dời các phần tử phía sau khi ghép nên chậm dần theo bình phương độ dài.

Chạy tay trên `gia 3 + 2 * 1 - 4 /` với gia = 1.000 (danh sách phần ban đầu: `[1000, 3, '+', 2, '*', 1, '-', 4, '/']`):

```text
Bước 1: toán tử đầu tiên '+' ở vị trí 2: 1000 + 3 = 1003 -> [1003, 2, '*', 1, '-', 4, '/']
Bước 2: toán tử đầu tiên '*' ở vị trí 2: 1003 * 2 = 2006 -> [2006, 1, '-', 4, '/']
Bước 3: toán tử đầu tiên '-' ở vị trí 2: 2006 - 1 = 2005 -> [2005, 4, '/']
Bước 4: toán tử đầu tiên '/' ở vị trí 2: 2005 // 4 = 501 -> [501]
Kết quả: 501
```

Mã giả:

```text
eval_v1(text, price)
    tokens = to_tokens(text, price)
    khi len(tokens) > 1:
        position = vi tri toan tu dau tien (quet tu 0), khong co -> bao INVALID
        neu position < 2: bao INVALID
        result = apply(tokens[position], tokens[position - 2], tokens[position - 1])
        tokens[position - 2 : position + 1] = [result]
    neu tokens[0] la toan tu: bao INVALID
    tra ve tokens[0]
```

Số phần tử bị duyệt, bị chép theo số phần n của công thức `gia` + n lần ` 1 +` (2n + 1 phần): mỗi vòng quét tới toán tử đầu tiên tốn 3 phép xét phần, n vòng → 3n phép xét; mỗi lần ghép dời toàn bộ phần còn lại sang trái 2 ô, tổng số phần bị dời là n(n − 1) ≈ n². Với n = 1.000: đo được 3.000 phép xét phần và 999.000 phần tử bị dời. Trường hợp xấu nhất (toán tử nằm cuối) thì bản thân mỗi lần quét cũng là O(n), tổng vẫn O(n²).

### Giải pháp 2

Ý tưởng: dùng một ngăn xếp kiểu biểu thức hậu tố chuẩn — duyệt các phần của công thức đúng một lần từ trái sang phải; gặp số hoặc `gia` thì đẩy vào ngăn xếp; gặp toán tử thì lấy hai số trên cùng của ngăn xếp (số sau là toán hạng phải, số trước là toán hạng trái), tính bằng `apply` rồi đẩy kết quả lại. Nếu gặp toán tử mà ngăn xếp có ít hơn hai số, hoặc hết công thức mà ngăn xếp không còn đúng một số thì báo không hợp lệ. Mỗi phần chỉ được xét một lần nên thời gian tuyến tính.

Chạy tay trên `gia 3 + 2 * 1 - 4 /` với gia = 1.000:

```text
gia -> đẩy 1000: [1000]
3   -> đẩy 3: [1000, 3]
'+' -> 1000 + 3 = 1003: [1003]
2   -> đẩy 2: [1003, 2]
'*' -> 1003 * 2 = 2006: [2006]
1   -> đẩy 1: [2006, 1]
'-' -> 2006 - 1 = 2005: [2005]
4   -> đẩy 4: [2005, 4]
'/' -> 2005 // 4 = 501: [501]
Hết công thức, ngăn xếp còn đúng một số: kết quả 501
```

Mã giả:

```text
eval_v2(text, price)
    tokens = to_tokens(text, price)
    stack = []
    voi moi token trong tokens:
        neu token la toan tu:
            neu len(stack) < 2: bao INVALID
            right = stack.pop(); left = stack.pop()
            stack.append(apply(token, left, right))
        khong thi: stack.append(token)
    neu len(stack) != 1: bao INVALID
    tra ve stack[0]
```

Số phần tử bị duyệt, chép theo số phần n: duyệt đúng 2n + 1 phần một lần; mỗi số được đẩy một lần (n + 1 lần đẩy), mỗi toán tử lấy ra 2 số và đẩy lại 1 kết quả (3n thao tác ngăn xếp) → tổng 4n + 1 thao tác. Với n = 1.000: đo được 2.001 phần được duyệt, 4.001 thao tác ngăn xếp. Tổng O(n).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n²) — mỗi vòng quét tìm toán tử và dời phần tử khi ghép; đo n = 1.000 / 2.000 / 4.000: **0,82 / 1,87 / 5,56 ms**; n = 16.000 là 65,72 ms (so với n = 8.000 là 18,51 ms) | O(n) — mỗi phần xử lý một lần; đo cùng bộ: **0,38 / 0,76 / 1,51 ms**; n = 16.000 là 5,96 ms; công thức 200.001 phần đo được 41 ms (đề yêu cầu dưới 1 giây) |
| Bộ nhớ phụ | O(1) ngoài danh sách phần vốn có do `to_tokens` tạo (sửa tại chỗ, không cấp cấu trúc mới) | O(n) cho ngăn xếp, tối đa bằng số phần tử số trong công thức |
| Độ dễ đọc | Bám sát mô tả "tìm toán tử đầu tiên, tính hai số trước nó, ghép lại" nhưng có vòng quét lồng và phép gán lát cắt | Ngắn, đúng khuôn mẫu ngăn xếp của biểu thức hậu tố, mỗi nhánh một việc |
| Dễ bảo trì | Khó hơn: phải xử lý ba kiểu lỗi riêng (không có toán tử, toán tử ở vị trí < 2, còn thừa phần) và dễ sai chỉ số khi ghép | Dễ hơn: chỉ kiểm tra số phần tử ngăn xếp ở hai chỗ, không đụng chỉ số |
| Phù hợp công thức dài | Kém: công thức vài nghìn phần đã chậm gấp 4–11 lần GP2 và tăng bình phương khi công thức dài ra | Rất tốt: 200.001 phần chỉ 41 ms, tuyến tính theo độ dài công thức |

Phiên bản Python, máy đo: Python 3.14.10, laptop i5-13420H (Intel UHD), Linux; `benchmark` đo 1 lần mỗi giải pháp cho từng n, lặp 3 lần, số dưới là lần thứ 2 (ba lần chênh dưới 10%).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 0,82 | 0,38 |
| 2.000 | 1,87 | 0,76 |
| 4.000 | 5,56 | 1,51 |

Khi n gấp đôi: GP1 tăng ×2,28 rồi ×2,97, càng lớn n càng tiến về ×4 (ở 8.000 → 16.000 tăng ×3,55) — đúng bậc hai; GP2 tăng ×2,00 rồi ×1,99 — đúng tuyến tính.

Lựa chọn và lý do: chọn **giải pháp 2** cho bài làm — `set_formula` và `promo_prices` đều gọi `eval_v2`, chức năng thử công thức có cả hai để đối chiếu. Hai cách cùng cho kết quả và cùng lỗi trên 300 công thức ngẫu nhiên, nhưng bảng so sánh cho thấy GP2 nhanh hơn 2–4 lần ở 1.000–4.000 toán tử, nhanh hơn ~11 lần ở 16.000 toán tử và chịu được công thức 200.001 phần trong 41 ms (đề yêu cầu dưới 1 giây), trong khi GP1 tăng theo bình phương độ dài; GP2 cũng dễ đọc và dễ bảo trì hơn. GP2 tốn thêm O(n) bộ nhớ ngăn xếp nhưng n nhỏ so với bộ nhớ máy và vẫn nằm trong giới hạn đề cho phép.
