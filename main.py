"""Chương trình menu dòng lệnh sao kê tài khoản MB Bank. Chạy: python main.py"""
from sao_ke import (
    add_tx,
    benchmark,
    capacity_steps,
    latest_first,
    make_txs,
    money,
)

BENCHMARK_SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def parse_positive_int(text, min_val, max_val, err_msg):
    """Chuyển chuỗi nhập thành số nguyên trong [min_val, max_val]; sai báo ValueError."""
    raw = text.strip()
    if not raw.isdigit():
        raise ValueError(err_msg)
    val = int(raw)
    if val < min_val or val > max_val:
        raise ValueError(err_msg)
    return val


def show_statement(txs):
    """Chức năng 1: nhập k và in k giao dịch mới nhất trước."""
    raw_k = input("Số giao dịch: ")
    try:
        k = parse_positive_int(raw_k, 1, 10**9, "Số giao dịch phải là số nguyên dương")
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    for tx in latest_first(txs, k):
        print(f"{tx[0]} | {tx[1]} | {money(tx[2])}")


def record_transaction(txs):
    """Chức năng 2: nhập nội dung và số tiền, ghi giao dịch mới."""
    content = input("Nội dung: ")
    amount_text = input("Số tiền (âm là tiền ra): ")
    try:
        tx = add_tx(txs, content, amount_text)
        print(f"Đã ghi {tx[0]}: {money(tx[2])}.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def observe_capacity():
    """Chức năng 3: nhập n (1-100) và in các mốc thay đổi getsizeof của list."""
    raw_n = input("Số phần tử (1-100): ")
    try:
        n = parse_positive_int(raw_n, 1, 100, "Số phần tử phải là số nguyên từ 1 đến 100")
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    print("số phần tử | getsizeof (byte)")
    for count, size_bytes in capacity_steps(n):
        print(f"{count} | {size_bytes}")


def run_benchmark():
    """Chức năng 4: đo thời gian chạy statement_slow và latest_first với 20.000, 40.000, 80.000."""
    rows = benchmark(BENCHMARK_SIZES)
    print("n | insert(0) (ms) | đọc từ cuối (ms)")
    for n, slow_ms, fast_ms in rows:
        print(f"{n} | {slow_ms:.2f} | {fast_ms:.2f}")


def main():
    """Vòng lặp menu chính của chương trình."""
    txs = make_txs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            show_statement(txs)
        elif choice == "2":
            record_transaction(txs)
        elif choice == "3":
            observe_capacity()
        elif choice == "4":
            run_benchmark()
        elif choice == "5":
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()