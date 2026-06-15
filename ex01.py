"""
main.py - Ví MoMo Giả Lập chạy trên CLI.

Chạy chương trình:
    python main.py
"""

import logging
import re


# ==============================================================
# CẤU HÌNH LOGGING
# ==============================================================

logging.basicConfig(
    filename="momo_transactions.log",
    filemode="a",                           # "a" = ghi tiếp, không xóa log cũ
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==============================================================
# CUSTOM EXCEPTIONS
# ==============================================================

class InvalidAmountError(Exception):
    """Lỗi khi người dùng nhập số tiền không hợp lệ (<= 0)."""


class InsufficientBalanceError(Exception):
    """Lỗi khi số dư trong ví không đủ để thực hiện giao dịch."""


# ==============================================================
# CLASS WALLET
# ==============================================================

class Wallet:
    """
    Mô phỏng ví điện tử MoMo.

    Attributes:
        balance (int): Số dư hiện tại, khởi tạo là 0 VND.
    """

    def __init__(self):
        """Khởi tạo ví với số dư ban đầu là 0 VND."""
        self.balance = 0

    def deposit(self, amount: int) -> None:
        """
        Nạp tiền vào ví.

        Args:
            amount (int): Số tiền cần nạp, phải lớn hơn 0.

        Raises:
            InvalidAmountError: Nếu amount <= 0.
        """
        if amount <= 0:
            logging.error(
                f"InvalidAmountError: Attempted to process {amount} VND."
            )
            raise InvalidAmountError(amount)

        self.balance += amount

        logging.info(
            f"Deposit successful: +{amount} VND. "
            f"Current Balance: {self.balance}"
        )

    def transfer(self, phone: str, amount: int) -> None:
        """
        Chuyển tiền đến một số điện thoại.

        Args:
            phone (str): Số điện thoại người nhận (đúng 10 chữ số).
            amount (int): Số tiền cần chuyển, phải lớn hơn 0.

        Raises:
            InvalidAmountError: Nếu amount <= 0.
            InsufficientBalanceError: Nếu số dư không đủ.
        """
        if amount <= 0:
            logging.error(
                f"InvalidAmountError: Attempted to process {amount} VND."
            )
            raise InvalidAmountError(amount)

        if amount > self.balance:
            logging.error(
                f"InsufficientBalanceError: Attempted to transfer "
                f"{amount} VND with balance {self.balance} VND."
            )
            raise InsufficientBalanceError(amount)

        # Giao dịch giá trị cao: ghi log WARNING trước khi xử lý
        if amount >= 10_000_000:
            logging.warning(
                f"High value transaction detected: "
                f"{amount} VND to {phone}"
            )

        self.balance -= amount

        logging.info(
            f"Transfer successful: -{amount} VND "
            f"to {phone}. Current Balance: {self.balance}"
        )

    def show_balance(self) -> int:
        """
        Trả về số dư hiện tại và ghi log.

        Returns:
            int: Số dư hiện tại trong ví.
        """
        logging.info(
            f"Balance checked. Current Balance: {self.balance}"
        )
        return self.balance


# ==============================================================
# HIỂN THỊ MENU
# ==============================================================

def display_menu() -> None:
    """In menu chính ra màn hình."""
    print("""
========== VÍ MOMO GIẢ LẬP ==========

    1. Nạp tiền vào ví
    2. Chuyển tiền
    3. Xem số dư hiện tại
    4. Thoát chương trình

=======================================
""")


# ==============================================================
# HÀM NHẬP LIỆU DÙNG CHUNG
# ==============================================================

def input_valid_amount(prompt: str) -> int:
    """
    Yêu cầu người dùng nhập số tiền cho đến khi nhập đúng kiểu số.
    Không kiểm tra âm/dương — logic đó thuộc về Wallet.

    Args:
        prompt (str): Câu hỏi hiển thị cho người dùng.

    Returns:
        int: Số tiền người dùng nhập vào.
    """
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            # Ghi log lỗi nhập liệu và yêu cầu nhập lại
            logging.error(
                "ValueError: Invalid numeric input."
            )
            print("Lỗi: Vui lòng nhập số hợp lệ (chỉ dùng chữ số).")


def input_valid_phone() -> str:
    """
    Yêu cầu người dùng nhập số điện thoại đúng định dạng 10 chữ số.
    Lặp lại cho đến khi hợp lệ — không bao giờ thoát về menu giữa chừng.

    Returns:
        str: Số điện thoại hợp lệ.
    """
    while True:
        phone = input("Nhập số điện thoại người nhận: ").strip()

        if re.fullmatch(r"\d{10}", phone):
            return phone

        logging.error(
            f"ValueError: Invalid phone number format: {phone}"
        )
        print("Lỗi: Số điện thoại phải đúng 10 chữ số. Vui lòng nhập lại.")


# ==============================================================
# XỬ LÝ TỪNG CHỨC NĂNG
# ==============================================================

def handle_deposit(wallet: Wallet) -> None:
    """
    Xử lý chức năng nạp tiền.
    Cho phép nhập lại nếu nhập chữ (ValueError).
    Thoát về menu nếu nhập số âm (InvalidAmountError).

    Args:
        wallet (Wallet): Đối tượng ví hiện tại.
    """
    print("\n--- NẠP TIỀN VÀO VÍ ---")

    # input_valid_amount đảm bảo người dùng nhập đúng kiểu số
    amount = input_valid_amount("Nhập số tiền cần nạp: ")

    try:
        wallet.deposit(amount)

        print(f"\nNạp tiền thành công: +{amount:,} VND")
        print(f"Số dư hiện tại: {wallet.balance:,} VND")

    except InvalidAmountError:
        # Wallet đã ghi log ERROR bên trong, chỉ thông báo người dùng
        print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")


def handle_transfer(wallet: Wallet) -> None:
    """
    Xử lý chức năng chuyển tiền.
    Yêu cầu nhập lại nếu sai định dạng SĐT hoặc nhập chữ.
    Thoát về menu nếu số dư không đủ hoặc số tiền âm.

    Args:
        wallet (Wallet): Đối tượng ví hiện tại.
    """
    print("\n--- CHUYỂN TIỀN ---")

    # Lấy SĐT hợp lệ — loop cho đến khi đúng 10 chữ số
    phone = input_valid_phone()

    # Lấy số tiền hợp lệ — loop cho đến khi nhập đúng kiểu số
    amount = input_valid_amount("Nhập số tiền cần chuyển: ")

    try:
        wallet.transfer(phone, amount)

        print(f"\nChuyển tiền thành công tới số điện thoại {phone}.")
        print(f"Số tiền đã chuyển: {amount:,} VND")
        print(f"Số dư còn lại: {wallet.balance:,} VND")

    except InvalidAmountError:
        print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")

    except InsufficientBalanceError:
        print("Giao dịch thất bại: Số dư của bạn không đủ.")
        print(f"Số dư hiện tại: {wallet.balance:,} VND")


def handle_show_balance(wallet: Wallet) -> None:
    """
    Hiển thị số dư hiện tại trong ví.

    Args:
        wallet (Wallet): Đối tượng ví hiện tại.
    """
    print("\n--- SỐ DƯ VÍ MOMO ---")
    print(f"Số dư hiện tại: {wallet.show_balance():,} VND")


# ==============================================================
# HÀM CHÍNH
# ==============================================================

def main() -> None:
    """
    Vòng lặp chính của ứng dụng CLI.
    Khởi tạo ví, hiển thị menu và điều phối các chức năng.
    """
    wallet = Wallet()

    while True:
        display_menu()

        choice = input("Chọn chức năng (1-4): ").strip()

        match choice:
            case "1":
                handle_deposit(wallet)
            case "2":
                handle_transfer(wallet)
            case "3":
                handle_show_balance(wallet)
            case "4":
                logging.info("System shutdown.")
                print("\nCảm ơn bạn đã sử dụng dịch vụ MoMo. Tạm biệt!")
                break
            case _:
                print("Lựa chọn không hợp lệ! Vui lòng nhập từ 1 đến 4.")


if __name__ == "__main__":
    main()