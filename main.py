"""Chương trình menu dòng lệnh quầy thu ngân Co.opmart. Chạy: python main.py"""
from quay_thu_ngan import make_store, join, serve, merge_v1, merge_v2, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CO.OPMART - QUẦY THU NGÂN =====")
    print("1. Xem hai quầy")
    print("2. Khách vào quầy")
    print("3. Đóng quầy 2, chuyển khách sang quầy 1")
    print("4. Phục vụ khách")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                print(f"Quầy 1: {store.lanes[0].to_text()}")
                print(f"Quầy 2: {store.lanes[1].to_text()}")

            case "2":
                lane_text = input("Quầy: ").strip()
                if lane_text not in ("1", "2"):
                    print("Lỗi: Quầy phải là 1 hoặc 2")
                else:
                    number = join(store, lane_text)
                    print(f"Khách số {number} vào quầy {lane_text}.")

            case "3":
                print("1. Giải pháp 1  2. Giải pháp 2")
                sub_choice = input("Chọn giải pháp: ").strip()
                match sub_choice:
                    case "1":
                        moved = merge_v1(store.lanes[0], store.lanes[1])
                        print(f"Đã chuyển {moved} khách sang quầy 1.")
                    case "2":
                        moved = merge_v2(store.lanes[0], store.lanes[1])
                        print(f"Đã chuyển {moved} khách sang quầy 1.")
                    case _:
                        print("Lựa chọn không hợp lệ.")

            case "4":
                lane_text = input("Quầy: ").strip()
                if lane_text not in ("1", "2"):
                    print("Lỗi: Quầy phải là 1 hoặc 2")
                elif store.lanes[int(lane_text) - 1].head is None:
                    print(f"Lỗi: Quầy {lane_text} không có khách")
                else:
                    number = serve(store, lane_text)
                    print(f"Quầy {lane_text} phục vụ khách số {number}.")

            case "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_v1, ms_v2 in benchmark(SIZES):
                    print(f"{n} | {ms_v1:.2f} | {ms_v2:.2f}")

            case "6":
                print("Co.opmart cảm ơn quý khách!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()