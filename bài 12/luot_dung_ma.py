"""Sổ lượt dùng mã khuyến mãi Xanh SM: mỗi mã có số lượt tối đa, mỗi khách chỉ dùng một mã một lần."""


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, chữ in hoa."""
    return text.strip().upper()


class PromoBook:
    def __init__(self):
        self._remaining = {}
        self._used = set()

    def add_code(self, code, max_uses):
        """Thêm mã với số lượt tối đa; trả dòng thông báo."""
        norm_code = normalize(code)
        if type(max_uses) is not int or max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        if norm_code in self._remaining:
            return f"Mã đã tồn tại: {norm_code}"
        self._remaining[norm_code] = max_uses
        return f"Đã thêm mã {norm_code} ({max_uses} lượt)"

    def use(self, customer, code):
        """Khách dùng mã; trả dòng thông báo. Chỉ trừ lượt khi áp dụng thành công."""
        norm_customer = normalize(customer)
        norm_code = normalize(code)

        # Kiểm tra đúng thứ tự: tồn tại -> đã dùng -> còn lượt
        if norm_code not in self._remaining:
            return f"Mã không tồn tại: {norm_code}"

        pair = (norm_customer, norm_code)
        if pair in self._used:
            return f"{norm_customer} đã dùng mã {norm_code}"

        left = self._remaining[norm_code]
        if left <= 0:
            return f"Mã {norm_code} đã hết lượt"

        # Chỉ cập nhật đồng thời khi áp dụng thành công
        new_left = left - 1
        self._remaining[norm_code] = new_left
        self._used.add(pair)
        return f"Áp dụng {norm_code} cho {norm_customer} (còn {new_left} lượt)"

    def remaining(self, code):
        """Số lượt còn lại của mã; mã không có thì trả -1."""
        norm_code = normalize(code)
        return self._remaining.get(norm_code, -1)


if __name__ == "__main__":
    book = PromoBook()
    print(book.add_code("XANH50", 2))
    print(book.add_code("xanh50 ", 5))
    print(book.add_code("SANBAY", 0))
    print(book.use("KH001", "XANH50"))
    print(book.use("kh001", " xanh50"))
    print(book.use("KH002", "XANH50"))
    print(book.use("KH003", "XANH50"))
    print(book.use("KH003", "TET2026"))
    print("Còn lại:", book.remaining("XANH50"), book.remaining("TET2026"))
