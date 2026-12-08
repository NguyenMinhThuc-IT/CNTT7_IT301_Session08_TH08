"""Nghiệp vụ gộp hàng chờ khi đóng quầy thu ngân ở siêu thị Co.opmart.

Khách lấy số thứ tự đến (số nguyên tăng dần) rồi vào quầy 1 hoặc 2; mỗi quầy là danh sách liên kết đơn có head, tail,
khách đứng theo số tăng dần. Đóng quầy 2 thì chuyển khách sang quầy 1, giữ thứ tự theo số.
Không dùng list Python để lưu hàng chờ.
"""
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Lane:
    """Danh sách liên kết đơn có head, tail."""

    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        """Có sẵn. Thêm value sau tail."""
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove_first(self):
        """Có sẵn. Lấy giá trị ở head; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return value

    def to_text(self):
        """Có sẵn. Chuỗi dạng "101 -> 104 -> None"."""
        parts, current = [], self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return " -> ".join(parts + ["None"])


class Store:
    """Có sẵn. Hai quầy và số thứ tự sẽ cấp tiếp theo."""

    def __init__(self):
        self.lanes = (Lane(), Lane())
        self.next_number = 101


def make_store():
    """Có sẵn. Siêu thị mẫu: số 101 đến 110 đã vào hai quầy."""
    store = Store()
    for number, lane in [(101, 0), (102, 1), (103, 1), (104, 0), (105, 0), (106, 1), (107, 1), (108, 1), (109, 0), (110, 1)]:
        store.lanes[lane].add_last(number)
    store.next_number = 111
    store.lanes[1].remove_first()                # khách 102 đã được phục vụ trước đó
    return store


def make_big_lanes(n):
    """Có sẵn. Hai quầy giả lập, mỗi quầy n khách: quầy 1 số chẵn, quầy 2 số lẻ."""
    a, b = Lane(), Lane()
    for k in range(n):
        a.add_last(2 * k)
        b.add_last(2 * k + 1)
    return a, b


def lane_index(text):
    """Có sẵn. "1" -> 0, "2" -> 1; sai báo ValueError("Quầy phải là 1 hoặc 2")."""
    text = text.strip()
    if text not in ("1", "2"):
        raise ValueError("Quầy phải là 1 hoặc 2")
    return int(text) - 1


def join(store, lane_text):
    """Cấp số tiếp theo cho khách vào quầy lane_text, trả về số đó."""
    idx = lane_index(lane_text)
    number = store.next_number
    store.lanes[idx].add_last(number)
    store.next_number += 1
    return number


def serve(store, lane_text):
    """Quầy lane_text phục vụ khách đầu hàng, trả về số; quầy trống báo ValueError("Quầy <k> không có khách")."""
    idx = lane_index(lane_text)
    lane = store.lanes[idx]
    if lane.head is None:
        raise ValueError(f"Quầy {idx + 1} không có khách")
    return lane.remove_first()


def merge_v1(a, b):
    """Giải pháp 1. Chuyển mọi node của b sang a để a tăng dần theo số; b thành rỗng; không tạo node mới, không dùng list;
    head, tail của cả hai đúng. Trả về số khách đã chuyển."""
    moved = 0
    while b.head is not None:
        # Tách từng node đầu tiên của quầy 2 (b)
        node = b.head
        b.head = b.head.next
        node.next = None
        moved += 1

        # Chèn node vừa tách vào đúng vị trí tăng dần trên quầy 1 (a) từ đầu danh sách
        if a.head is None:
            a.head = node
            a.tail = node
        elif node.value < a.head.value:
            node.next = a.head
            a.head = node
        else:
            prev = a.head
            while prev.next is not None and prev.next.value <= node.value:
                prev = prev.next
            node.next = prev.next
            prev.next = node
            if node.next is None:
                a.tail = node

    b.tail = None
    return moved


def merge_v2(a, b):
    """Giải pháp 2: cùng kết quả, cách làm khác, nhanh hơn rõ rệt; hai quầy 100.000 khách mỗi quầy trong 1 giây."""
    if b.head is None:
        return 0

    # Đếm số khách ở quầy 2 trước khi nối con trỏ
    moved = 0
    counter = b.head
    while counter is not None:
        moved += 1
        counter = counter.next

    # Nếu quầy 1 đang rỗng, chuyển nguyên chuỗi của quầy 2 sang quầy 1 trong O(1)
    if a.head is None:
        a.head = b.head
        a.tail = b.tail
        b.head = None
        b.tail = None
        return moved

    p1 = a.head
    p2 = b.head

    # Chọn node đầu tiên có giá trị nhỏ hơn làm head mới (không tạo node giả mới)
    if p1.value <= p2.value:
        merged_head = p1
        p1 = p1.next
    else:
        merged_head = p2
        p2 = p2.next

    merged_tail = merged_head

    # Trộn hai chuỗi tăng dần bằng hai con trỏ trong một lần đi thẳng O(n + m)
    while p1 is not None and p2 is not None:
        if p1.value <= p2.value:
            merged_tail.next = p1
            merged_tail = p1
            p1 = p1.next
        else:
            merged_tail.next = p2
            merged_tail = p2
            p2 = p2.next

    # Nối phần chuỗi còn lại và cập nhật tail chuẩn xác
    if p1 is not None:
        merged_tail.next = p1
        a.tail = a.tail
    else:
        merged_tail.next = p2
        a.tail = b.tail

    a.head = merged_head
    b.head = None
    b.tail = None
    return moved


def benchmark(sizes, number=1):
    """Với từng n: đo (ms) mỗi giải pháp trên một cặp make_big_lanes(n) mới (thời gian tạo không tính). Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        def run_v1():
            a, b = make_big_lanes(n)
            merge_v1(a, b)

        def run_v2():
            a, b = make_big_lanes(n)
            merge_v2(a, b)

        # Đo thời gian tạo dữ liệu riêng để trừ ra, chỉ tính đúng thời gian gọi merge
        setup_cost = timeit.timeit(lambda: make_big_lanes(n), number=number)
        ms_v1 = max(1e-6, (timeit.timeit(run_v1, number=number) - setup_cost) / number * 1000)
        ms_v2 = max(1e-6, (timeit.timeit(run_v2, number=number) - setup_cost) / number * 1000)
        rows.append((n, ms_v1, ms_v2))
    return rows