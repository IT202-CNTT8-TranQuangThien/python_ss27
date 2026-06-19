from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, account_holder, initial_balance=0):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        self._account_number = account_number
        self._account_holder = " ".join(account_holder.strip().upper().split())
        self.__balance = float(initial_balance)

    @property
    def account_number(self):
        return self._account_number

    @property
    def account_holder(self):
        return self._account_holder

    @property
    def balance(self):
        return self.__balance

    @balance.setter
    def balance(self, value):
        self.__balance = float(value)

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, account_holder, initial_balance=0, interest_rate=0.05):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return False
        self.balance += amount
        return True

    def withdraw(self, amount):
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0.")
            return False
        penalty = amount * 0.02
        total_deduction = amount + penalty
        if self.balance >= total_deduction:
            self.balance -= total_deduction
            print(f"Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")
            print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
            return True
        else:
            print("Số dư không đủ để thực hiện giao dịch (bao gồm cả phí phạt 2%).")
            return False

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        print(f"Số dư trước tính lãi: {self.balance:,.0f} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100}%")
        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
        self.balance += interest
        print(f"Số dư mới sau khi cộng lãi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, account_holder, initial_balance=0, credit_limit=20000000):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return False
        self.balance += amount
        return True

    def withdraw(self, amount):
        if amount <= 0:
            print("Số tiền rút phải lớn hơn 0.")
            return False
        if self.balance - amount >= -self.credit_limit:
            self.balance -= amount
            if self.balance < 0:
                print(f"Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
            else:
                print(f"Rút tiền thành công!")
            return True
        else:
            print("Lỗi: Vượt quá hạn mức thấu chi cho phép.")
            return False


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            cashback = amount * 0.01
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
            return cashback
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, account_holder, initial_balance=0, interest_rate=0.05):
        super().__init__(account_number, account_holder, initial_balance, interest_rate)

    def deposit(self, amount):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0.")
            return False
        self.balance += amount
        cashback = self.cashback_reward(amount)
        self.balance += cashback
        return True


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        if account.balance >= amount or (
                isinstance(account, CreditAccount) and account.balance - amount >= -account.credit_limit):
            account.withdraw(amount)
            return True
        return False


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        if account.balance >= amount or (
                isinstance(account, CreditAccount) and account.balance - amount >= -account.credit_limit):
            account.withdraw(amount)
            return True
        return False


def process_payment(payment_gateway, account, amount):
    try:
        if not hasattr(payment_gateway, 'execute_pay'):
            raise AttributeError
        success = payment_gateway.execute_pay(account, amount)
        if success:
            print("Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {account.balance:,.0f} VND.")
        else:
            print("Thanh toán thất bại do tài khoản không đủ hạn mức hoặc số dư.")
    except AttributeError:
        print("Lỗi: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")

        choice = input("Chọn chức năng (1-7): ")

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ")

            acc_num = input("Nhập số tài khoản 10 chữ số: ")
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            name = input("Nhập tên chủ tài khoản: ")

            try:
                if type_choice == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    current_account = SavingsAccount(acc_num, name, initial_balance=10000000, interest_rate=rate)
                    print(f"\nMở tài khoản Tiết kiệm thành công!")
                elif type_choice == "2":
                    limit = float(input("Nhập hạn mức tín dụng (ví dụ 20000000): "))
                    current_account = CreditAccount(acc_num, name, initial_balance=0, credit_limit=limit)
                    print(f"\nMở tài khoản Tín dụng thành công!")
                elif type_choice == "3":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                    current_account = HybridAccount(acc_num, name, initial_balance=10000000, interest_rate=rate)
                    print(f"\nMở tài khoản Đa năng Hybrid thành công!")
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue

                accounts.append(current_account)
                print(f"Chủ tài khoản: {current_account.account_holder}")
            except Exception as e:
                print(f"Lỗi khởi tạo: {e}")

        elif choice == "2":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue

            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_holder}")
            print(f"Số dư: {current_account.balance:,.0f} VND")

            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")

            print("\nThứ tự kế thừa (MRO) của lớp này:")
            for cls in type(current_account).__mro__:
                print(f" -> {cls.__name__}")

        elif choice == "3":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản.")
                continue

            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_choice = input("Chọn giao dịch (1-2): ")
            amount = float(input("Nhập số tiền: "))

            if tx_choice == "1":
                if current_account.deposit(amount):
                    print(f"Nạp tiền thành công!")
                    print(f"Số dư mới: {current_account.balance:,.0f} VND")
            elif tx_choice == "2":
                if isinstance(current_account, SavingsAccount) and not isinstance(current_account, HybridAccount):
                    current_account.withdraw(amount)
                else:
                    if current_account.withdraw(amount):
                        print(f"Số tiền rút: {amount:,.0f} VND")
                        print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")

        elif choice == "4":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản.")
                continue

            print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
            if isinstance(current_account, SavingsAccount):
                current_account.apply_interest()
            else:
                print("Tính năng không hỗ trợ cho loại tài khoản này.")

        elif choice == "5":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản.")
                continue

            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(
                f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account.balance:,.0f} VND)")

            other_accounts = [acc for acc in accounts if acc.account_number != current_account.account_number]
            if not other_accounts:
                print("Hệ thống chưa có tài khoản đối ứng khác để so sánh. Hãy tạo thêm tài khoản mới.")
                continue

            print("Danh sách tài khoản đối ứng khả dụng:")
            for idx, acc in enumerate(other_accounts):
                print(f"{idx}. {acc.account_number} ({acc.account_holder} - Số dư: {acc.balance:,.0f} VND)")

            idx_choice = int(input("Chọn tài khoản đối ứng (B) từ danh sách hệ thống: "))
            account_b = other_accounts[idx_choice]

            if current_account < account_b:
                print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
            else:
                print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")

            total_money = current_account + account_b
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_money:,.0f} VND.")

        elif choice == "6":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản.")
                continue

            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            gateway_choice = input("Chọn cổng thanh toán (1-2): ")
            amount = float(input("Nhập số tiền hóa đơn: "))

            if gateway_choice == "1":
                gateway = VNPayGateway()
            elif gateway_choice == "2":
                gateway = ViettelMoneyGateway()
            else:
                gateway = object()

            process_payment(gateway, current_account, amount)

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 7.")


if __name__ == "__main__":
    main()