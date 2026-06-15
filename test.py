"""
test_wallet.py - Unit Test cho class Wallet.

Chạy test:
    python -m unittest test_wallet.py -v
"""

import unittest

from main import Wallet, InvalidAmountError, InsufficientBalanceError


class TestWallet(unittest.TestCase):
    """Bộ test tự động cho class Wallet."""

    def setUp(self):
        """Tạo ví mới trước mỗi test — đảm bảo các test độc lập nhau."""
        self.wallet = Wallet()

    # ----------------------------------------------------------
    # TEST 1: Nạp tiền thành công → số dư tăng đúng
    # ----------------------------------------------------------
    def test_deposit_success(self):
        """Nạp 500,000 VND → balance phải bằng 500,000."""
        self.wallet.deposit(500_000)
        self.assertEqual(self.wallet.balance, 500_000)

    # ----------------------------------------------------------
    # TEST 2: Chuyển tiền thành công → số dư giảm đúng
    # ----------------------------------------------------------
    def test_transfer_success(self):
        """Nạp 500,000 → chuyển 200,000 → balance còn 300,000."""
        self.wallet.deposit(500_000)
        self.wallet.transfer("0987654321", 200_000)
        self.assertEqual(self.wallet.balance, 300_000)

    # ----------------------------------------------------------
    # TEST 3: Chuyển tiền khi số dư không đủ
    # ----------------------------------------------------------
    def test_transfer_insufficient_balance(self):
        """Số dư 100,000 → chuyển 500,000 → phải raise InsufficientBalanceError."""
        self.wallet.deposit(100_000)

        with self.assertRaises(InsufficientBalanceError):
            self.wallet.transfer("0987654321", 500_000)

    # ----------------------------------------------------------
    # TEST 4: Nạp tiền âm → phải raise InvalidAmountError
    # ----------------------------------------------------------
    def test_invalid_amount_deposit(self):
        """Nạp -100,000 VND → phải raise InvalidAmountError."""
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(-100_000)

    # ----------------------------------------------------------
    # TEST 5: Chuyển tiền âm → phải raise InvalidAmountError
    # ----------------------------------------------------------
    def test_invalid_amount_transfer(self):
        """Nạp 500,000 → chuyển -50,000 → phải raise InvalidAmountError."""
        self.wallet.deposit(500_000)

        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer("0987654321", -50_000)


if __name__ == "__main__":
    unittest.main(verbosity=2)