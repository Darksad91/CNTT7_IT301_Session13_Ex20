"""Tra xe theo biển số đọc từ camera cổng bãi xe Xanh SM, kể cả khi camera đọc nhầm một ký tự."""
import re


LOOK_ALIKE = {"0": "D", "D": "0", "8": "B", "B": "8", "1": "I", "I": "1", "5": "S", "S": "5", "2": "Z", "Z": "2"}
_PLATE_PATTERN = re.compile(r"^[0-9]{2}[A-Z][0-9]{4,5}$")


def normalize_plate(raw):
    """Có sẵn. Bỏ dấu gạch, dấu chấm, khoảng trắng; chữ in hoa. Ví dụ "30A-123.45" thành "30A12345"."""
    return raw.replace("-", "").replace(".", "").replace(" ", "").upper()


def is_valid_plate(plate):
    """Biển (đã chuẩn hóa) hợp lệ: 2 chữ số, 1 chữ cái, rồi 4 hoặc 5 chữ số."""
    return _PLATE_PATTERN.fullmatch(plate) is not None


class PlateIndex:
    def __init__(self):
        self._plates = {}

    def add(self, raw, vehicle):
        """Ghi biển số của một xe; trả dòng thông báo."""
        plate = normalize_plate(raw)
        if not is_valid_plate(plate):
            return f"Biển số không hợp lệ: {plate}"
        if plate in self._plates:
            return f"Biển số đã có: {plate} ({self._plates[plate]})"
        self._plates[plate] = vehicle
        return f"Đã ghi {plate} -> {vehicle}"

    def find(self, raw):
        """Mã xe của biển số đọc được, không có thì None."""
        plate = normalize_plate(raw)
        return self._plates.get(plate)

    def find_similar(self, raw):
        """Các biển đã ghi khác biển đọc được đúng một ký tự theo bảng LOOK_ALIKE, theo thứ tự vị trí ký tự."""
        plate = normalize_plate(raw)
        matches = []
        for idx, ch in enumerate(plate):
            alt = LOOK_ALIKE.get(ch)
            if alt is not None:
                candidate = plate[:idx] + alt + plate[idx + 1:]
                if candidate in self._plates:
                    matches.append(candidate)
        return matches

    def gate_message(self, raw):
        """Dòng hiển thị ở cổng bãi xe."""
        plate = normalize_plate(raw)
        if plate in self._plates:
            return f"Mở cổng: {plate} ({self._plates[plate]})"
        similar = self.find_similar(plate)
        if similar:
            candidates = ", ".join(f"{p} ({self._plates[p]})" for p in similar)
            return f"Kiểm tra lại: {plate} có thể là {candidates}"
        return f"Không có xe: {plate}"


if __name__ == "__main__":
    index = PlateIndex()
    for raw, vehicle in [("30A-123.45", "XE1001"), ("51F-888.12", "XE1002"), ("30A 12346", "XE1003"),
                         ("30a12345", "XE1009"), ("3OA-111.11", "XE1004"), ("29D-555.10", "XE1005")]:
        print(index.add(raw, vehicle))
    for raw in ("30A12345", "51F-BB8.12", "30A-I23.45", "290-555.10", "30A-123.4S", "30A-123.47"):
        print(index.gate_message(raw))
