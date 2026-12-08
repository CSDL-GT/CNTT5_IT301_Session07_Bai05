# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem sao kê gần nhất** (`latest_first`) | `k`: chuỗi nhập qua `input()` (`str`), chuyển sang số nguyên dương (`int`) | In tối đa `k` giao dịch gần nhất (mới nhất trước), mỗi dòng dạng `<mã> \| <nội dung> \| <+/-tiền>` | - **Bẫy 1 (`k > len(txs)`):** In toàn bộ lịch sử hiện có.<br>- **Bẫy 1 (lịch sử rỗng):** Không in dòng giao dịch nào.<br>- **Bẫy 4 (`300.000` giao dịch):** Xử lý xong trong `< 1` giây.<br>- **Bẫy 5 (`k` sai: `0`, âm, chữ, rỗng):** In `Lỗi: Số giao dịch phải là số nguyên dương`. |
| **2. Ghi giao dịch** (`add_tx`) | `content`: chuỗi mô tả (`str`)<br>`amount_text`: chuỗi số tiền (`str`, số nguyên khác `0`, có thể kèm `+` hoặc `-`) | Thêm giao dịch `[MBxxx, content, amount]` vào cuối `txs` và in `Đã ghi <mã>: <+/-tiền>.` | - **Bẫy 2 (nội dung rỗng / toàn dấu cách):** In `Lỗi: Nội dung không được để trống`.<br>- **Bẫy 2 (số tiền sai: `0`, `-0`, `1.5`, chữ, rỗng, chỉ có dấu `-`):** In `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` và giữ nguyên lịch sử. |
| **3. Quan sát dung lượng list** (`capacity_steps`) | `n`: chuỗi nhập qua `input()` (`str`), chuyển sang số nguyên `int` trong `[1, 100]` | In tiêu đề `số phần tử \| getsizeof (byte)` và các mốc `(số phần tử, getsizeof)` mỗi khi dung lượng bộ nhớ thay đổi | - **Bẫy 3:** Trả về đúng các mốc đo bằng `sys.getsizeof()` trên chính máy đang chạy.<br>- **Bẫy 5 (`n` ngoài `[1, 100]`, `0`, chữ, rỗng):** In `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100`. |
| **4. Đo bản cũ và bản mới** (`benchmark`) | Không cần nhập thêm (chạy cố định `n = 20.000, 40.000, 80.000`) | In bảng `n \| insert(0) (ms) \| đọc từ cuối (ms)` với thời gian thực thi của hai cách | - **Bẫy 4:** Bản mới đọc ngược chỉ số và `append` chạy tuyến tính $O(n)$, nhanh hơn hàng chục lần so với `insert(0)`. |
| **5. Thoát & Nhập menu sai** | `choice`: chuỗi lựa chọn menu (`str`) | Nhập `5`: in `Cảm ơn quý khách đã sử dụng MB Bank!` và thoát vòng lặp | - **Bẫy 5 (nhập ngoài `1..5`, ví dụ `'x'`):** In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiển thị lại menu. |

## 2. Luồng chương trình

```text
BẮT ĐẦU
  txs <- make_txs()
  LẶP VÔ HẠN:
    show_menu()
    choice <- input("Chọn chức năng (1-5): ").strip()

    NẾU choice == "1":
      raw_k <- input("Số giao dịch: ")
      THỬ chuyển raw_k thành số nguyên k >= 1:
        Nếu không hợp lệ -> in "Lỗi: Số giao dịch phải là số nguyên dương"
        Nếu hợp lệ:
          result <- latest_first(txs, k)
          Với mỗi tx trong result:
            in "<tx[0]> | <tx[1]> | <money(tx[2])>"

    NGƯỢC LẠI NẾU choice == "2":
      content <- input("Nội dung: ")
      amount_text <- input("Số tiền (âm là tiền ra): ")
      THỬ:
        tx <- add_tx(txs, content, amount_text)
        in "Đã ghi <tx[0]>: <money(tx[2])>."
      BẮT ValueError err:
        in "Lỗi: <err>"

    NGƯỢC LẠI NẾU choice == "3":
      raw_n <- input("Số phần tử (1-100): ")
      THỬ chuyển raw_n thành số nguyên n trong [1, 100]:
        Nếu không hợp lệ -> in "Lỗi: Số phần tử phải là số nguyên từ 1 đến 100"
        Nếu hợp lệ:
          in "số phần tử | getsizeof (byte)"
          Với mỗi (count, size_bytes) trong capacity_steps(n):
            in "<count> | <size_bytes>"

    NGƯỢC LẠI NẾU choice == "4":
      rows <- benchmark((20000, 40000, 80000))
      in "n | insert(0) (ms) | đọc từ cuối (ms)"
      Với mỗi (n, slow_ms, fast_ms) trong rows:
        in "<n> | <slow_ms:.2f> | <fast_ms:.2f>"

    NGƯỢC LẠI NẾU choice == "5":
      in "Cảm ơn quý khách đã sử dụng MB Bank!"
      THOÁT vòng lặp

    NGƯỢC LẠI:
      in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
KẾT THÚC
```

## 3. insert(0) và đọc từ cuối

* **Số phần tử bị dịch khi `statement_slow` dựng sao kê $n$ giao dịch:**
  Ở bước thứ $i$ ($i = 0, 1, \dots, n - 1$), danh sách `result` đang có $i$ phần tử; lệnh `result.insert(0, tx)` phải dịch toàn bộ $i$ tham chiếu sang phải 1 vị trí. Tổng số phần tử bị dịch là:
  $$0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$$
  Ví dụ với $n = 80.000$, tổng số tham chiếu bị dịch lên tới $\frac{80.000 \times 79.999}{2} \approx 3,2 \times 10^9$ lượt.
* **Độ phức tạp Big-O:**
  * `statement_slow` (`insert(0)`): **$O(n^2)$** thời gian, $O(n)$ bộ nhớ phụ.
  * `latest_first` (đọc ngược chỉ số từ cuối và `append`): **$O(k)$** thời gian (với $k \le n$; trường hợp lấy toàn bộ $k = n$ là **$O(n)$**), $O(k)$ bộ nhớ phụ.

Phiên bản Python, máy đo: Python 3.10+ (64-bit, `number = 3` lượt đo bằng `timeit`)

| n | insert(0) (ms) | Đọc từ cuối (ms) |
|---|---|---|
| 20.000 | 243.28 | 8.78 |
| 40.000 | 924.04 | 27.02 |
| 80.000 | 4455.83 | 86.67 |

* **Nhận xét khi $n$ tăng gấp đôi:** Thời gian chạy của `insert(0)` tăng xấp xỉ **4 lần** ($2^2$, đúng quy luật bậc hai $O(n^2)$), trong khi cách đọc từ cuối chỉ tăng tuyến tính $O(n)$ và nhanh hơn gấp **30–50 lần** ở mốc $n = 80.000$.

## 4. Mốc dung lượng list (n = 40)

| Số phần tử | getsizeof (byte) | Tăng thêm |
|---|---|---|
| 0 | 56 | — (header ban đầu của `list` rỗng) |
| 1 | 88 | +32 byte (`4` ô tham chiếu $\times$ 8 byte) |
| 5 | 120 | +32 byte (`+4` ô tham chiếu $\times$ 8 byte) |
| 9 | 184 | +64 byte (`+8` ô tham chiếu $\times$ 8 byte) |
| 17 | 248 | +64 byte (`+8` ô tham chiếu $\times$ 8 byte) |
| 25 | 312 | +64 byte (`+8` ô tham chiếu $\times$ 8 byte) |
| 33 | 376 | +64 byte (`+8` ô tham chiếu $\times$ 8 byte) |

Vì sao `append` tính trung bình vẫn nhanh:
* Python sử dụng chiến lược **cấp phát dư dung lượng (over-allocation)** theo tỉ lệ với kích thước hiện tại của `list` (khoảng $12,5\%$ cộng thêm hằng số nhỏ). Khi vùng nhớ cũ đầy ở kích thước $k$, Python xin cấp phát vùng nhớ mới lớn hơn hẳn (thêm $\Omega(k)$ ô trống) và sao chép $k$ tham chiếu sang.
* Nhờ khoảng trống dự phòng $\Omega(k)$ vừa được tạo ra, $\Omega(k)$ lần gọi `append` tiếp theo chỉ việc gán trực tiếp vào ô trống sẵn có với chi phí **$O(1)$** mà không cần cấp phát hay sao chép lại.
* Khi chia đều chi phí sao chép $O(k)$ ở lần mở rộng cho $\Omega(k)$ lần `append` liền sau đó, chi phí trung bình (amortized) cho mỗi lần `append` là **$O(1)$**.