"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        match choice:
            case "1":
                print(f"Công thức: {shop.formula}")
                for code, name, price, promo in promo_prices(shop):
                    print(f"{code} | {name} | {money(price)} -> {money(promo)}")
            case "2":
                text = input("Công thức: ")
                try:
                    formula = set_formula(shop, text)
                except ValueError as error:
                    print(f"Lỗi: {error}")
                    continue
                print(f"Đã áp dụng: {formula}")
            case "3":
                print("1. Giải pháp 1")
                print("2. Giải pháp 2")
                pick = input("Chọn giải pháp: ").strip()
                if pick not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue
                text = input("Công thức: ")
                price_text = input("Giá: ").strip()
                if not price_text.isdigit():
                    print("Lỗi: Giá phải là số nguyên không âm")
                    continue
                try:
                    if pick == "1":
                        value = eval_v1(text, int(price_text))
                    else:
                        value = eval_v2(text, int(price_text))
                except ValueError as error:
                    print(f"Lỗi: {error}")
                    continue
                print(f"Kết quả: {money(value)}")
            case "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_1, ms_2 in benchmark(SIZES):
                    print(f"{n} | {ms_1:.1f} | {ms_2:.1f}")
            case "5":
                print("Đã lưu công thức. Tạm biệt!")
                return
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
