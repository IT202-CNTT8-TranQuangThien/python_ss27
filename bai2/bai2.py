from abc import ABC, abstractmethod


class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name, initial_stock=0):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự.")
        self._product_code = product_code
        self._product_name = " ".join(product_name.strip().upper().split())
        self.__stock_quantity = float(initial_stock)

    @property
    def product_code(self):
        return self._product_code

    @property
    def product_name(self):
        return self._product_name

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    @stock_quantity.setter
    def stock_quantity(self, value):
        self.__stock_quantity = float(value)

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return int(self.stock_quantity) + int(other.stock_quantity)

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return isinstance(product_code, str) and len(product_code) == 10

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, initial_stock=0, required_temperature=-18):
        super().__init__(product_code, product_name, initial_stock)
        self.required_temperature = float(required_temperature)

    def import_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng nhập phải lớn hơn 0.")
            return False
        self.stock_quantity += quantity
        return True

    def export_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng xuất phải lớn hơn 0.")
            return False
        penalty = quantity * 0.05
        total_deduction = quantity + penalty
        if self.stock_quantity >= total_deduction:
            self.stock_quantity -= total_deduction
            print("Xuất kho thành công!")
            print(f"Số lượng yêu cầu: {quantity} đơn vị")
            print(f"Số lượng hao hụt bảo quản (5%): {penalty} đơn vị")
            print(f"Tổng số lượng khấu trừ trong kho: {total_deduction} đơn vị")
            return True
        else:
            print("Số lượng tồn kho không đủ để xuất (bao gồm 5% hao hụt).")
            return False

    def apply_cooling_cost(self):
        cost = abs(self.required_temperature) * self.stock_quantity * 100
        print(f"Số lượng tồn kho hiện tại: {self.stock_quantity} đơn vị")
        print(f"Nhiệt độ yêu cầu: {self.required_temperature} độ C")
        print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, initial_stock=0, max_safety_limit=500):
        super().__init__(product_code, product_name, initial_stock)
        self.max_safety_limit = float(max_safety_limit)

    def import_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng nhập phải lớn hơn 0.")
            return False
        if self.stock_quantity + quantity > self.max_safety_limit:
            print(
                f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
            return False
        self.stock_quantity += quantity
        return True

    def export_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng xuất phải lớn hơn 0.")
            return False
        if self.stock_quantity >= quantity:
            self.stock_quantity -= quantity
            return True
        else:
            print("Số lượng tồn kho không đủ để xuất.")
            return False


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, product_name, initial_stock=0, required_temperature=-18, max_safety_limit=500):
        ColdStorageProduct.__init__(self, product_code, product_name, initial_stock, required_temperature)
        self.max_safety_limit = float(max_safety_limit)

    def import_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng nhập phải lớn hơn 0.")
            return False
        if self.stock_quantity + quantity > self.max_safety_limit:
            print(
                f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
            return False
        return ColdStorageProduct.import_stock(self, quantity)

    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        return product.export_stock(quantity)


class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        return product.export_stock(quantity)


def dispatch_to_carrier(carrier_agent, product, quantity):
    try:
        if not hasattr(carrier_agent, 'ship_package'):
            raise AttributeError
        success = carrier_agent.ship_package(product, quantity)
        if success:
            print("Xác thực đối tác bằng Duck Typing thành công!")
            print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity} đơn vị.")
            print(f"Số lượng tồn kho cập nhật: {product.stock_quantity} đơn vị.")
        else:
            print("Bàn giao vận chuyển thất bại do không đủ điều kiện xuất kho.")
    except AttributeError:
        print("Lỗi: Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới (Chọn loại sản phẩm)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho (Đa hình)")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho (Overloading)")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba (Duck Typing)")
        print("7. Thoát chương trình")
        print("==========================================")

        choice = input("Chọn chức năng (1-7): ")

        if choice == "1":
            print("\n--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
            print("1. Cold Storage Product (Hàng Đông Lạnh)")
            print("2. Hazardous Product (Hàng Nguy Hiểm)")
            print("3. Hybrid Premium Product (Hàng Lai Cao Cấp)")
            type_choice = input("Chọn loại sản phẩm (1-3): ")

            code = input("Nhập mã sản phẩm 10 ký tự: ")
            if not BaseProduct.validate_product_code(code):
                print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự.")
                continue

            name = input("Nhập tên sản phẩm: ")

            try:
                if type_choice == "1":
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    current_product = ColdStorageProduct(code, name, initial_stock=100, required_temperature=temp)
                    print("\nĐăng ký sản phẩm Đông Lạnh thành công!")
                elif type_choice == "2":
                    limit = float(input("Nhập hạn mức an toàn tối đa (ví dụ 500): "))
                    current_product = HazardousProduct(code, name, initial_stock=100, max_safety_limit=limit)
                    print("\nĐăng ký sản phẩm Nguy Hiểm thành công!")
                elif type_choice == "3":
                    temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                    limit = float(input("Nhập hạn mức an toàn tối đa (ví dụ 200): "))
                    current_product = HybridPremiumProduct(code, name, initial_stock=100, required_temperature=temp,
                                                           max_safety_limit=limit)
                    print("\nĐăng ký sản phẩm Lai Cao Cấp thành công!")
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue

                products.append(current_product)
                print(f"Tên sản phẩm: {current_product.product_name}")
            except Exception as e:
                print(f"Lỗi khởi tạo: {e}")

        elif choice == "2":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm. Vui lòng đăng ký sản phẩm ở Chức năng 1 trước.")
                continue

            print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
            print(f"Loại sản phẩm: {type(current_product).__name__}")
            print(f"Chuỗi kho: {current_product.warehouse_name}")
            print(f"Mã sản phẩm: {current_product.product_code}")
            print(f"Tên sản phẩm: {current_product.product_name}")
            print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")

            if hasattr(current_product, 'required_temperature'):
                print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
            if hasattr(current_product, 'max_safety_limit'):
                print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")

            print("\nThứ tự kế thừa (MRO) của lớp này:")
            for cls in type(current_product).__mro__:
                print(f" -> {cls.__name__}")

        elif choice == "3":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue

            print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
            print("1. Nhập kho")
            print("2. Xuất kho")
            tx_choice = input("Chọn giao dịch (1-2): ")
            qty = float(input("Nhập số lượng: "))

            if tx_choice == "1":
                if current_product.import_stock(qty):
                    print("Nhập kho thành công!")
                    print(f"Số lượng tồn kho mới: {current_product.stock_quantity} đơn vị")
            elif tx_choice == "2":
                if isinstance(current_product, ColdStorageProduct):
                    current_product.export_stock(qty)
                else:
                    if current_product.export_stock(qty):
                        print("Xuất kho thành công!")
                        print(f"Số lượng yêu cầu: {qty} đơn vị")
                        print(f"Số lượng tồn kho mới: {current_product.stock_quantity} đơn vị")

        elif choice == "4":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue

            print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
            if isinstance(current_product, ColdStorageProduct):
                current_product.apply_cooling_cost()
            else:
                print("Tính năng không hỗ trợ cho loại sản phẩm này.")

        elif choice == "5":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue

            print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO (OPERATOR OVERLOADING) ---")
            print(
                f"Sản phẩm hiện tại (A): {current_product.product_name} (Tồn kho: {current_product.stock_quantity} đơn vị)")

            other_products = [p for p in products if p.product_code != current_product.product_code]
            if not other_products:
                print("Hệ thống chưa có lô hàng đối ứng khác để so sánh. Hãy đăng ký thêm mã sản phẩm mới.")
                continue

            print("Danh sách sản phẩm đối ứng khả dụng:")
            for idx, p in enumerate(other_products):
                print(f"{idx}. {p.product_code} ({p.product_name} - Tồn kho: {p.stock_quantity} đơn vị)")

            idx_choice = int(input("Chọn sản phẩm đối ứng (B) từ danh sách: "))
            product_b = other_products[idx_choice]

            if current_product < product_b:
                print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B.")
            else:
                print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A LỚN HƠN HOẶC BẰNG tồn kho sản phẩm B.")

            total_qty = current_product + product_b
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total_qty} đơn vị.")

        elif choice == "6":
            if not current_product:
                print("Hệ thống chưa có thông tin sản phẩm.")
                continue

            print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
            print("1. Vận chuyển qua đối tác FedEx")
            print("2. Vận chuyển qua đối tác DHL")
            carrier_choice = input("Chọn đối tác vận chuyển (1-2): ")
            qty = float(input("Nhập số lượng hàng hóa bàn giao: "))

            if carrier_choice == "1":
                carrier = FedExCarrier()
            elif carrier_choice == "2":
                carrier = DHLCarrier()
            else:
                carrier = object()

            dispatch_to_carrier(carrier, current_product, qty)

        elif choice == "7":
            print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng nhập từ 1 đến 7.")


if __name__ == "__main__":
    main()