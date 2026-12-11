HEX_CHARS = set("0123456789ABCDEFabcdef")


def is_valid_hex(text: str) -> bool:
    """Boş olmayan metnin yalnızca geçerli onaltılık karakterlerden oluşup oluşmadığını kontrol eder."""
    return len(text) > 0 and all(ch in HEX_CHARS for ch in text)


class Memory:
    """256 baytlık (00..FF) bellek ve program yükleyici."""

    SIZE = 256

    def __init__(self) -> None:
        self.cells: list[int] = [0] * self.SIZE
        self.initial_cells: list[int] = [0] * self.SIZE

    def _normalize_addr(self, addr: int) -> int:
        """Adresi 1 baytlık (00..FF) bellek sınırına sarar."""
        return addr & 0xFF

    def read_byte(self, addr: int) -> int:
        """Belirtilen adresten (00..FF) 1 baytlık (0..255) değer okur."""
        return self.cells[self._normalize_addr(addr)] & 0xFF

    def write_byte(self, addr: int, val: int) -> None:
        """Belirtilen adrese (00..FF) 1 baytlık (0..255) değer yazar."""
        self.cells[self._normalize_addr(addr)] = val & 0xFF

    def snapshot_initial(self) -> None:
        """Yükleme tamamlandığında başlangıç bellek durumunu kaydeder."""
        self.initial_cells = list(self.cells)

    def get_changed_cells(self) -> list[tuple[int, int]]:
        """Başlangıç durumuna göre değeri değişen (adres, yeni_değer) listesini döndürür."""
        changed: list[tuple[int, int]] = []
        for addr in range(self.SIZE):
            if self.cells[addr] != self.initial_cells[addr]:
                changed.append((addr, self.cells[addr]))
        return changed

    def load_program(self, filepath: str) -> tuple[bool, list[str]]:
        """
        Program dosyasını okur, tüm satırları doğrular ve belleğe yükler.
        Hata varsa (False, hatalar_listesi) döner; program çalıştırılmaz.
        """
        errors: list[str] = []
        parsed_items: list[tuple[int, str]] = []

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except OSError as exc:
            return False, [f"File error: {exc}"]

        for line_no, raw_line in enumerate(lines, start=1):
            # ';' karakterinden sonraki açıklamayı at ve kenar boşluklarını temizle
            content = raw_line.split(";", 1)[0].strip()
            if not content:
                continue

            if ":" not in content:
                errors.append(f"Line {line_no}: missing : in '{content}'")
                continue

            addr_part, val_part = content.split(":", 1)
            addr_str = addr_part.strip()
            val_str = val_part.strip()

            if len(addr_str) != 2 or not is_valid_hex(addr_str):
                errors.append(f"Line {line_no}: invalid address in '{content}'")
                continue

            if len(val_str) not in (2, 4) or not is_valid_hex(val_str):
                errors.append(f"Line {line_no}: invalid hex value '{content}'")
                continue

            addr = int(addr_str, 16)
            parsed_items.append((addr, val_str))

        if errors:
            return False, errors

        # Belleği sıfırla ve satırları sırayla yaz
        self.cells = [0] * self.SIZE
        for addr, val_str in parsed_items:
            if len(val_str) == 2:
                self.write_byte(addr, int(val_str, 16))
            else:
                # 4 hex basamak = 2 bayt komut (yüksek bayt addr, düşük bayt addr+1)
                self.write_byte(addr, int(val_str[0:2], 16))
                self.write_byte(addr + 1, int(val_str[2:4], 16))

        self.snapshot_initial()
        return True, []
