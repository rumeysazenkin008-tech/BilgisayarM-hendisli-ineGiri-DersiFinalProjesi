HEX_CHARS = set("0123456789ABCDEFabcdef")


def is_valid_hex(s: str) -> bool:
    return len(s) > 0 and all(c in HEX_CHARS for c in s)


class Memory:
    def __init__(self):
        self.cells = [0] * 256
        self.initial_cells = [0] * 256

    def read(self, addr: int) -> int:
        return self.cells[addr & 0xFF]

    def write(self, addr: int, val: int) -> None:
        self.cells[addr & 0xFF] = val & 0xFF

    def get_changed_cells(self) -> list[tuple[int, int]]:
        changed = []
        for i in range(256):
            if self.cells[i] != self.initial_cells[i]:
                changed.append((i, self.cells[i]))
        return changed

    def load_file(self, filepath: str) -> tuple[bool, list[str]]:
        """
        Program dosyasını okur ve belleğe yükler.
        Hata varsa (False, hata_listesi) döner, program çalıştırılmaz.
        """
        errors = []
        parsed_entries = []

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except OSError as e:
            return False, [f"File error: {e}"]

        for line_num, raw_line in enumerate(lines, start=1):
            # Yorumları (;) temizle
            code_part = raw_line.split(";", 1)[0].strip()
            if not code_part:
                continue

            if ":" not in code_part:
                errors.append(f"Line {line_num}: missing : in '{code_part}'")
                continue

            parts = code_part.split(":", 1)
            addr_str = parts[0].strip()
            val_str = parts[1].strip()

            # Adres kontrolü (tam 2 hex basamak)
            if len(addr_str) != 2 or not is_valid_hex(addr_str):
                errors.append(f"Line {line_num}: invalid address '{code_part}'")
                continue

            # Değer kontrolü (2 veya 4 hex basamak)
            if len(val_str) not in (2, 4) or not is_valid_hex(val_str):
                errors.append(f"Line {line_num}: invalid hex value '{code_part}'")
                continue

            addr = int(addr_str, 16)
            if len(val_str) == 4 and addr > 0xFE:
                errors.append(f"Line {line_num}: 2-byte instruction exceeds memory at '{code_part}'")
                continue

            parsed_entries.append((addr, val_str))

        if errors:
            return False, errors

        for addr, val_str in parsed_entries:
            if len(val_str) == 2:
                self.cells[addr] = int(val_str, 16)
            else:
                self.cells[addr] = int(val_str[0:2], 16)
                self.cells[(addr + 1) & 0xFF] = int(val_str[2:4], 16)

        self.initial_cells = list(self.cells)
        return True, []