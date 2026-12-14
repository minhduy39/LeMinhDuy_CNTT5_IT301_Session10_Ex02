"""Nghiệp vụ hàng chờ cuộc gọi tổng đài chăm sóc khách hàng Mobifone.

Cuộc gọi là tuple (mã, số điện thoại); gọi trước được nghe trước. Hàng chờ là LinkedQueue: danh sách liên kết đơn
có head (cuộc gọi được nhận tiếp theo), tail (cuộc gọi vừa đến) và _size. Không dùng list Python để lưu hàng chờ.
"""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Hàng đợi: thêm ở tail, lấy ở head."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0
        self.issued = 0

    def enqueue(self, value):
        """Thêm value vào cuối hàng."""
        new_node = Node(value)
        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def dequeue(self):
        """Lấy và trả về phần tử đầu hàng; rỗng báo IndexError("hàng đợi rỗng"). Lấy phần tử cuối cùng thì tail về None."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        removed_node = self.head
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return removed_node.value

    def peek(self):
        """Trả về phần tử đầu hàng, không lấy ra; rỗng báo IndexError("hàng đợi rỗng")."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        return self.head.value

    def is_empty(self):
        """True nếu hàng đợi rỗng."""
        return self._size == 0

    def size(self):
        """Số phần tử, không duyệt."""
        return self._size


def incoming(queue, phone_text):
    """Cuộc gọi đến từ số phone_text (bỏ khoảng trắng hai đầu; 10 chữ số, bắt đầu bằng 0; sai báo
    ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")). Số đang chờ thì báo ValueError("Số <số> đang trong hàng chờ").
    Mã "CG" + số lượt đã cấp (3 chữ số). Trả về cuộc gọi."""
    if not isinstance(phone_text, str):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    phone = phone_text.strip()
    if len(phone) != 10 or not phone.startswith("0") or not phone.isdigit():
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    # Kiểm tra số điện thoại đã tồn tại trong hàng chờ hiện tại chưa
    current = queue.head
    while current is not None:
        if current.value[1] == phone:
            raise ValueError(f"Số {phone} đang trong hàng chờ")
        current = current.next

    queue.issued += 1
    call_code = f"CG{queue.issued:03d}"
    call_record = (call_code, phone)
    queue.enqueue(call_record)
    return call_record


def answer(queue):
    """Tổng đài viên nhận cuộc gọi đầu hàng; hàng trống báo ValueError("Không có cuộc gọi đang chờ"). Trả về cuộc gọi."""
    if queue.is_empty():
        raise ValueError("Không có cuộc gọi đang chờ")
    return queue.dequeue()


def make_queue():
    """Có sẵn. Hàng chờ mẫu 3 cuộc gọi."""
    queue = LinkedQueue()
    for phone in ["0901234567", "0912000111", "0388765432"]:
        incoming(queue, phone)
    return queue


def waiting(queue):
    """Có sẵn. List các cuộc gọi đang chờ, đầu hàng trước (chỉ để in)."""
    result, current = [], queue.head
    while current is not None:
        result.append(current.value)
        current = current.next
    return result