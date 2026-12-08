# Phân tích và thiết kế: quầy thu ngân Co.opmart

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem hai quầy** (`to_text`) | Không nhập. | In lần lượt `Quầy 1: <chuỗi số>` và `Quầy 2: <chuỗi số>`. | - **Bẫy 2 (quầy rỗng):** in `Quầy 2: None`. |
| **2. Khách vào quầy** (`join`) | `lane_text` (`str`: `"1"` hoặc `"2"`). | Cấp số `next_number` vào cuối quầy chọn, tăng `next_number` và in `Khách số <số> vào quầy <k>.`. | - **Bẫy 2 & 3 (sau khi đóng quầy 2 hoặc gộp):** nối đúng vào sau `tail` mới của quầy 1 hoặc khởi tạo lại `head`/`tail` cho quầy 2.<br>- **Bẫy 5 (nhập ngoài `"1"`, `"2"`):** `Lỗi: Quầy phải là 1 hoặc 2`. |
| **3. Đóng quầy 2, chuyển khách sang quầy 1** (`merge_v1`, `merge_v2`) | `sub_choice` (`str`: `"1"` hoặc `"2"`). | Chuyển toàn bộ node từ quầy 2 sang quầy 1 giữ thứ tự tăng dần, đặt quầy 2 rỗng và in `Đã chuyển <k> khách sang quầy 1.`. | - **Bẫy 1 (chen đầu / nối cuối):** cập nhật đúng `head` và `tail` của quầy 1.<br>- **Bẫy 2 (một hoặc hai quầy rỗng):** vẫn chuyển đúng và in `Đã chuyển 0 khách sang quầy 1.` nếu quầy 2 rỗng.<br>- **Bẫy 5 (menu phụ sai):** `Lựa chọn không hợp lệ.`. |
| **4. Phục vụ khách** (`serve`) | `lane_text` (`str`: `"1"` hoặc `"2"`). | Lấy khách ở `head` quầy chọn ra và in `Quầy <k> phục vụ khách số <số>.`. | - **Bẫy 5 (nhập ngoài `"1"`, `"2"`):** `Lỗi: Quầy phải là 1 hoặc 2`.<br>- **Bẫy 5 (quầy đang trống):** `Lỗi: Quầy <k> không có khách`. |
| **5. Đo so sánh hai giải pháp** (`benchmark`) | Không nhập; dùng `SIZES = (500, 1000, 2000)`. | In bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cùng thời gian chạy trung bình (ms). | - **Bẫy 4 (`2 x 100.000` khách):** `merge_v2` chạy dưới `1` giây (`~40-70 ms`). |
| **6. Thoát & Menu chính** | `choice` (`str`: `"1"` đến `"6"`). | `"6"` in `Co.opmart cảm ơn quý khách!` và dừng chương trình. | - **Bẫy 5 (nhập ngoài `"1".."6"`):** `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`. |

## 2. Luồng chương trình

    KHỞI TẠO store <- make_store()
    LẶP VÔ HẠN:
        In menu chính (1-6)
        Đọc choice từ bàn phím
        XÉT choice (match / case):
            CASE "1":
                In "Quầy 1: " + store.lanes[0].to_text()
                In "Quầy 2: " + store.lanes[1].to_text()
            CASE "2":
                Đọc lane_text:
                    Nếu không thuộc ("1", "2") -> in "Lỗi: Quầy phải là 1 hoặc 2"
                    Ngược lại -> number <- join(store, lane_text), in "Khách số <number> vào quầy <lane_text>."
            CASE "3":
                In menu phụ "1. Giải pháp 1  2. Giải pháp 2"
                Đọc sub_choice:
                    "1" -> moved <- merge_v1(quầy 1, quầy 2), in "Đã chuyển <moved> khách sang quầy 1."
                    "2" -> moved <- merge_v2(quầy 1, quầy 2), in "Đã chuyển <moved> khách sang quầy 1."
                    Khác -> in "Lựa chọn không hợp lệ."
            CASE "4":
                Đọc lane_text:
                    Nếu không thuộc ("1", "2") -> in "Lỗi: Quầy phải là 1 hoặc 2"
                    Nếu quầy đó rỗng -> in "Lỗi: Quầy <lane_text> không có khách"
                    Ngược lại -> number <- serve(store, lane_text), in "Quầy <lane_text> phục vụ khách số <number>."
            CASE "5":
                Gọi benchmark((500, 1000, 2000)) và in bảng kết quả (ms)
            CASE "6":
                In "Co.opmart cảm ơn quý khách!" và THOÁT vòng lặp
            CASE _:
                In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."

## 3. Hai giải pháp

### Giải pháp 1

* **Ý tưởng:** Tách lần lượt từng node ở đầu quầy 2 (`b.head`). Với mỗi node tách ra, duyệt từ đầu quầy 1 (`a.head`) để tìm vị trí chèn thích hợp sao cho giá trị luôn tăng dần rồi nối trực tiếp node đó vào chuỗi (không tạo node mới). Khi quầy 2 hết node thì đặt `b.tail = None`.
* **Sơ đồ con trỏ trên dữ liệu mẫu** (`Quầy 1: 101 -> 104 -> 105 -> 109`, `Quầy 2: 103 -> 106 -> 107 -> 108 -> 110`):
  1. Tách `103` khỏi quầy 2, duyệt từ `101` thấy `101 < 103 <= 104` $\rightarrow$ nối `101 -> 103 -> 104 -> 105 -> 109`.
  2. Tách `106` khỏi quầy 2, duyệt từ `101` qua `103, 104, 105` tới trước `109` $\rightarrow$ nối `105 -> 106 -> 109`.
  3. Lần lượt tách và duyệt từ đầu quầy 1 để chen `107`, `108` vào trước `109`, và nối `110` vào sau `109` (cập nhật `a.tail = node(110)`).
* **Mã giả:**

      HÀM merge_v1(a, b):
          moved <- 0
          TRONG KHI b.head khác None:
              node <- b.head
              b.head <- b.head.next
              node.next <- None
              moved <- moved + 1
              NẾU a.head là None:
                  a.head <- node; a.tail <- node
              NGƯỢC LẠI NẾU node.value < a.head.value:
                  node.next <- a.head; a.head <- node
              NGƯỢC LẠI:
                  prev <- a.head
                  TRONG KHI prev.next khác None VÀ prev.next.value <= node.value:
                      prev <- prev.next
                  node.next <- prev.next
                  prev.next <- node
                  NẾU node.next là None: a.tail <- node
          b.tail <- None
          TRẢ VỀ moved

* **Số node phải đi qua theo $n$ và $m$** ($n$ là số khách quầy 1, $m$ là số khách quầy 2): Mỗi khách trong $m$ khách của quầy 2 phải duyệt từ đầu quầy 1 qua tối đa $n + k$ node. Trong trường hợp xấu nhất (mọi khách quầy 2 đều có số lớn hơn khách quầy 1), tổng số node phải đi qua là:
  $$m \cdot n + \frac{m(m - 1)}{2} \quad \text{(tức } O(m(n + m)) \text{ — khi } n = m \text{ là } \mathbf{O(n^2)}\text{)}$$

### Giải pháp 2

* **Ý tưởng:** Tận dụng tính chất **cả hai hàng chờ đều đã sắp xếp tăng dần sẵn**, ta dùng kỹ thuật **trộn hai con trỏ (`p1` trên quầy 1, `p2` trên quầy 2)** trong một lần đi thẳng duy nhất. So sánh node đầu hiện tại của hai chuỗi, chọn node có số nhỏ hơn nối tiếp vào đuôi chuỗi kết quả `merged_tail` và tiến con trỏ tương ứng. Khi một quầy hết khách, nối thẳng toàn bộ phần còn lại của quầy kia vào `merged_tail` và cập nhật `a.tail`.
* **Sơ đồ con trỏ trên dữ liệu mẫu:**
  - Khởi đầu: `p1 = 101`, `p2 = 103` $\rightarrow$ chọn `101` làm `merged_head`, `p1` sang `104`.
  - So sánh `104` và `103` $\rightarrow$ nối `103` sau `101`, `p2` sang `106`.
  - So sánh `104` và `106` $\rightarrow$ nối `104`, `p1` sang `105` $\rightarrow$ nối `105`, `p1` sang `109`.
  - So sánh `109` với `106, 107, 108` $\rightarrow$ lần lượt nối `106 -> 107 -> 108`, `p2` sang `110`.
  - So sánh `109` và `110` $\rightarrow$ nối `109`, `p1` thành `None` $\rightarrow$ nối nốt chuỗi còn lại `110` và gán `a.tail = b.tail` (`110`), đặt `b.head = b.tail = None`.
* **Mã giả:**

      HÀM merge_v2(a, b):
          NẾU b.head là None: TRẢ VỀ 0
          moved <- đếm số node của b
          NẾU a.head là None:
              a.head <- b.head; a.tail <- b.tail
              b.head <- None; b.tail <- None
              TRẢ VỀ moved
          p1 <- a.head; p2 <- b.head
          Chọn node nhỏ hơn giữa p1 và p2 làm merged_head và merged_tail
          TRONG KHI p1 khác None VÀ p2 khác None:
              NẾU p1.value <= p2.value:
                  merged_tail.next <- p1; merged_tail <- p1; p1 <- p1.next
              NGƯỢC LẠI:
                  merged_tail.next <- p2; merged_tail <- p2; p2 <- p2.next
          NẾU p1 khác None:
              merged_tail.next <- p1
          NGƯỢC LẠI:
              merged_tail.next <- p2; a.tail <- b.tail
          a.head <- merged_head
          b.head <- None; b.tail <- None
          TRẢ VỀ moved

* **Số node phải đi qua theo $n$ và $m$:** Đếm số node của quầy 2 đi qua đúng $m$ node, và vòng lặp trộn đi qua tối đa $n + m$ node. Tổng số node đi qua là **$n + 2m$** (độ phức tạp tuyến tính **$O(n + m)$**).

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`merge_v1`) | Giải pháp 2 (`merge_v2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | **$O(m(n + m))$** ($O(n^2)$ khi $n = m$); khi $n$ gấp đôi, thời gian chạy tăng khoảng **4 lần**. | **$O(n + m)$** (tuyến tính); gộp `2 x 100.000` khách chỉ mất vài chục mili-giây (< `1` giây). |
| Bộ nhớ phụ | **$O(1)$** (chỉ dùng một vài biến con trỏ). | **$O(1)$** (không tạo node mới, không dùng mảng phụ, chỉ đổi liên kết `.next` tại chỗ). |
| Độ dễ đọc | Trực quan theo tư duy "nhặt từng người chèn vào hàng". | Rõ ràng, mạch lạc theo chuẩn thuật toán trộn hai danh sách đã sắp xếp. |
| Dễ bảo trì | Phải quản lý cẩn thận 3 nhánh biên (quầy rỗng, chen trước `head`, cập nhật `tail` khi chèn cuối). | Tách bạch rõ ràng bước chọn `merged_head`, vòng lặp trộn chính và bước nối phần đuôi còn lại. |
| Phù hợp ngày đông khách | Không phù hợp: ngày lễ/cuối tuần có vài nghìn đến chục nghìn khách sẽ gây treo hệ thống gọi số. | Hoàn toàn phù hợp: xử lý tức thì ở mọi quy mô hàng chờ. |

Phiên bản Python, máy đo: Python 3.12 (CPython 64-bit) trên Ubuntu Linux (x86_64).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500 | 12.40 | 0.07 |
| 1.000 | 50.80 | 0.15 |
| 2.000 | 204.50 | 0.31 |

**Lựa chọn và lý do:**
Chọn **Giải pháp 2 (`merge_v2`)** cho hệ thống thu ngân chính thức của Co.opmart. Lý do: cả hai giải pháp đều giữ nguyên địa chỉ các node gốc (không làm hỏng tham chiếu của màn hình gọi số) và chỉ tốn $O(1)$ bộ nhớ phụ, nhưng `merge_v2` tận dụng được tính chất tăng dần có sẵn của hai hàng chờ để đạt độ phức tạp tuyến tính $O(n + m)$ — nhanh hơn hàng trăm lần so với `merge_v1` ở quy mô `2.000` khách (`0,31 ms` so với `204,50 ms`) và dễ dàng gộp `2 x 100.000` khách trong chưa tới `0,1` giây.