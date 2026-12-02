"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""

from doi_soat import (
    make_books,
    money,
    add_tx,
    summary,
    reconcile_v1,
    reconcile_v2,
    benchmark,
)

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in "(không có)"."""
    only_system, only_bank, mismatch = result

    if len(only_system) == 0:
        print("Chỉ có ở hệ thống: (không có)")
    else:
        print("Chỉ có ở hệ thống: " + ", ".join(only_system))

    if len(only_bank) == 0:
        print("Chỉ có ở ngân hàng: (không có)")
    else:
        print("Chỉ có ở ngân hàng: " + ", ".join(only_bank))

    if len(mismatch) == 0:
        print("Lệch số tiền: (không có)")
    else:
        parts = []
        for code, sys_amount, bank_amount in mismatch:
            parts.append(
                f"{code} hệ thống {money(sys_amount)}, ngân hàng {money(bank_amount)}"
            )
        print("Lệch số tiền: " + ", ".join(parts))


def add_menu(system, bank):
    """Chức năng 2, menu phụ: 1 sổ hệ thống, 2 sao kê ngân hàng; hỏi mã và số tiền."""
    print("1. Sổ hệ thống  2. Sao kê ngân hàng")
    choice = input("Chọn sổ: ").strip()

    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code_text = input("Mã giao dịch: ")
    amount_text = input("Số tiền (đồng): ")
    try:
        new_tx = add_tx(book, code_text, amount_text)
        print(f"Đã thêm {new_tx[0]} {money(new_tx[1])}. Sổ có {len(book)} giao dịch.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def reconcile_menu(system, bank):
    """Chức năng 3, menu phụ: chọn giải pháp 1 hoặc 2 rồi in kết quả."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()

    if choice == "1":
        result = reconcile_v1(system, bank)
        print_result(result)
    elif choice == "2":
        result = reconcile_v2(system, bank)
        print_result(result)
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")

    prev_ms1 = 0
    prev_ms2 = 0
    for row in rows:
        n = row[0]
        ms1 = row[1]
        ms2 = row[2]

        if prev_ms1 == 0:
            text1 = f"{ms1:.1f}"
        else:
            text1 = f"{ms1:.1f} (x{ms1 / prev_ms1:.1f})"

        if prev_ms2 == 0:
            text2 = f"{ms2:.1f}"
        else:
            text2 = f"{ms2:.1f} (x{ms2 / prev_ms2:.1f})"

        print(f"{n} | {text1} | {text2}")
        prev_ms1 = ms1
        prev_ms2 = ms2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    system, bank = make_books()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            sys_count, sys_total = summary(system)
            bank_count, bank_total = summary(bank)
            print(f"Hệ thống: {sys_count} giao dịch, tổng {money(sys_total)}")
            print(f"Ngân hàng: {bank_count} giao dịch, tổng {money(bank_total)}")
        elif choice == "2":
            add_menu(system, bank)
        elif choice == "3":
            reconcile_menu(system, bank)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
