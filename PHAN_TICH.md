# Phân tích và thiết kế: tổng đài Mobifone

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | không nhập | Mỗi cuộc gọi một dòng `<i>. <mã> \| <số điện thoại>` (đầu hàng trước), rồi `Đang chờ: <n> cuộc gọi` | Hàng trống: không có dòng cuộc gọi, chỉ in `Đang chờ: 0 cuộc gọi` |
| 2. Có cuộc gọi đến | 1 chuỗi: số điện thoại (bỏ khoảng trắng hai đầu) | `Đã xếp <mã> (<số>), vị trí <p>.` (p là vị trí trong hàng, tính cả cuộc gọi vừa xếp) | Số thiếu, thừa chữ số, không bắt đầu bằng 0, có chữ, rỗng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`; số đang chờ: `Lỗi: Số <số> đang trong hàng chờ`; hàng giữ nguyên, mã không bị tiêu |
| 3. Nhận cuộc gọi | không nhập | `Đang nghe <mã> (<số>).` | Hàng trống: `Lỗi: Không có cuộc gọi đang chờ` |
| 4. Xem cuộc gọi tiếp theo | không nhập | `Tiếp theo: <mã> (<số>)` (không lấy ra, xem hai lần vẫn cùng cuộc gọi) | Hàng trống: `Không có cuộc gọi đang chờ.` |
| 5 / Menu | 1 chuỗi: lựa chọn | `Tổng đài kết thúc ca trực. Tạm biệt!` | Menu sai (`x`, `7`, Enter trống): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hỏi lại |

Các bẫy dữ liệu:

- Nhận hết rồi có cuộc gọi mới: lấy phần tử cuối cùng phải đưa cả `head` và `tail` về `None`, sau đó cuộc gọi mới vào hàng rỗng.
- Số đang chờ gọi lại thì báo lỗi; số đã được nghe xong thì gọi lại bình thường, nhưng mã mới không dùng lại mã cũ (mã dựa trên số lượt đã cấp, `issued`).

## 2. Luồng chương trình

```
queue = make_queue()          # CG001, CG002, CG003; issued = 3
lặp mãi:
    in menu, đọc lựa chọn (bỏ khoảng trắng hai đầu)
    "1": in từng cuộc gọi của waiting(queue) và "Đang chờ: n cuộc gọi" (n = queue.size())
    "2": đọc số điện thoại; incoming; ValueError thì in "Lỗi: ..."
         không thì in "Đã xếp <mã> (<số>), vị trí <size>."
    "3": answer; ValueError thì in "Lỗi: ..."; không thì in "Đang nghe <mã> (<số>)."
    "4": hàng trống thì in "Không có cuộc gọi đang chờ."; không thì in "Tiếp theo: ..." (peek)
    "5": in lời chào, thoát vòng lặp
    ngược lại: in "Lựa chọn không hợp lệ..." rồi lặp lại

incoming(queue, phone_text):
    bỏ khoảng trắng; sai dạng (không đủ 10 chữ số, không bắt đầu bằng 0) thì báo ValueError
    duyệt hàng chờ: số đã có thì báo ValueError
    issued += 1; cuộc gọi = ("CG" + issued 3 chữ số, số); enqueue; trả cuộc gọi

enqueue(value):  node mới; nếu tail là None thì head = tail = node
                 ngược lại tail.next = node, tail = node; _size += 1
dequeue():       rỗng thì báo IndexError; head = head.next; nếu head thành None thì tail = None;
                 _size -= 1; trả giá trị của node cũ
```

## 3. Sơ đồ head, tail

Hàng mẫu (3 cuộc gọi):

```
head              tail
 |                 |
CG001 -> CG002 -> CG003 -> None            _size = 3
```

**Nhận cuộc gọi (`dequeue`):** `head` tiến lên node kế tiếp, `tail` không đổi.

```
        head       tail
         |          |
CG001   CG002 -> CG003 -> None             _size = 2     (CG001 đã nghe)
```

**Có cuộc gọi đến (`enqueue` `CG004`):** `tail.next` trỏ vào node mới, rồi `tail` chuyển sang node mới; `head` không đổi.

```
head                  tail
 |                     |
CG002 -> CG003 -> CG004 -> None            _size = 3     (vị trí 3)
```

**Nhận đến khi hết** (ba lần `dequeue`: `CG002`, `CG003`, `CG004`):

```
sau CG002:   head = CG003, tail = CG004            _size = 2
sau CG003:   head = CG004, tail = CG004            _size = 1   (head và tail cùng một node)
sau CG004:   head = None,  tail = None             _size = 0   (lấy node cuối cùng: tail PHẢI về None)
```

**Nhận khi hàng trống:** `dequeue` báo `IndexError("hàng đợi rỗng")`; `answer` bắt lại thành `ValueError("Không có cuộc gọi đang chờ")`, chương trình không dừng.

**Có cuộc gọi mới khi hàng rỗng (`CG005`):** `tail` đang là `None` nên node mới vừa là `head` vừa là `tail`.

```
head, tail
 |
CG005 -> None                              _size = 1     (vị trí 1)
```

Nếu quên đưa `tail` về `None` khi lấy node cuối, `tail` vẫn trỏ vào node đã bị gỡ; cuộc gọi mới nối sau node đó chứ không vào hàng, nên `head` vẫn là `None` và cuộc gọi mới biến mất khỏi hàng (đúng lỗi "hết cuộc gọi rồi có cuộc gọi mới thì hệ thống báo lỗi").

## 4. Big-O và so với list

**Vì sao cần cả `head` và `tail`:**

- `head` để lấy đầu hàng ngay: `dequeue`, `peek` chỉ cần đọc, đổi `head`, không duyệt.
- `tail` để thêm cuối ngay: `enqueue` nối thẳng sau `tail`. Nếu chỉ có `head`, mỗi lần thêm phải duyệt từ `head` tới node cuối (n bước). Nếu chỉ có `tail`, danh sách liên kết đơn không đi ngược được nên không lấy được phần tử đầu.

| Phương thức | Big-O | Lý do |
|---|---|---|
| `enqueue` | O(1) | Nối sau `tail`, đổi `tail`, tăng `_size` |
| `dequeue` | O(1) | Đổi `head`, giảm `_size` |
| `peek` | O(1) | Đọc giá trị ở `head` |
| `is_empty` | O(1) | So `_size` với 0 |
| `size` | O(1) | Trả `_size`, không duyệt |
| `answer` | O(1) | Một lần `dequeue` |
| `incoming` | O(n) | Phải duyệt hàng để kiểm tra số đang chờ (phần `enqueue` vẫn O(1)) |
| `waiting` | O(n) | Duyệt hết hàng để in |

**Vì sao `list.pop(0)` không phù hợp khi hàng chờ dài:** `pop(0)` lấy phần tử đầu rồi dồn n − 1 tham chiếu sang trái, mỗi lần O(n). Hàng 100.000 cuộc gọi mà nhận hết một lượt thì tổng số tham chiếu bị dịch khoảng n(n − 1) / 2, cỡ 5 × 10⁹, nên giờ cao điểm hàng càng dài thì nhận cuộc gọi càng chậm. `LinkedQueue.dequeue` chỉ đổi con trỏ nên mỗi lần O(1), nhận hết cả hàng chỉ tốn khoảng n bước. Đổi lại, mỗi node phải giữ thêm một con trỏ `next`, tốn bộ nhớ hơn list.