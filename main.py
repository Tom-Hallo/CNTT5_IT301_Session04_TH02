"""Chương trình menu dòng lệnh tiết kiệm tích lũy Techcombank. Chạy: python main.py"""
from tiet_kiem import money, parse_money, parse_rate, balance_after, months_to_reach, yearly_table


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====")
    print("1. Nhập tiền gửi và lãi suất")
    print("2. Số dư sau n tháng")
    print("3. Số tháng để đạt mục tiêu")
    print("4. Bảng số dư cuối mỗi năm")
    print("5. Thoát")


def read_count(prompt, low, high, message):
    """Đọc một số nguyên từ low đến high; sai báo ValueError(message)."""
    text = input(prompt).strip()
    if not text.isdigit() or not (low <= int(text) <= high):
        raise ValueError(message)
    return int(text)


def main():
    """Vòng lặp menu. Chức năng 2-4 cần nhập thông tin ở chức năng 1 trước."""
    principal = None
    rate_bp = None

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            try:
                p = parse_money(input("Tiền gửi (đồng): "))
                r = parse_rate(input("Lãi suất (%/năm): "))
                principal, rate_bp = p, r
                print(f"Đã lưu: gửi {money(principal)}, lãi {rate_bp / 100:.2f}%/năm.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "2":
            if principal is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                continue
            try:
                months = read_count("Số tháng: ", 1, 600, "Số tháng phải là số nguyên từ 1 đến 600")
                bal = balance_after(principal, rate_bp, months)
                print(f"Sau {months} tháng: {money(bal)}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            if principal is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                continue
            try:
                target = parse_money(input("Số tiền mục tiêu (đồng): "))
                needed = months_to_reach(principal, rate_bp, target)
                print(f"Cần {needed} tháng để đạt {money(target)}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            if principal is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                continue
            try:
                years = read_count("Số năm: ", 1, 50, "Số năm phải là số nguyên từ 1 đến 50")
                table = yearly_table(principal, rate_bp, years)
                for idx, bal in enumerate(table, start=1):
                    print(f"Năm {idx}: {money(bal)}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "5":
            print("Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
