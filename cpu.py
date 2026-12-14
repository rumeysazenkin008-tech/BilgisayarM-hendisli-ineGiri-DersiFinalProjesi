<<<<<<< HEAD
=======

    # Rol B - CPU cekirdegi (cpu.py)

MAX_STEPS = 1000


def to_signed_8bit(value: int) -> int:
    """8-bit isaretsiz degeri (0..255) ikiye tumleyen isaretli tam sayiya (-128..127) cevirir."""
    value &= 0xFF
    return value - 256 if value >= 0x80 else value


def to_unsigned_8bit(value: int) -> int:
    """Tam sayiyi 8-bit araligina (0..255) sararak maskeler."""
    return value & 0xFF


def rotate_right_8bit(value: int, count: int) -> int:
    """8-bit degeri 'count' kez saga dondurur."""
    value &= 0xFF
    shift = count & 0x07  # 8 bitlik dondurmede her 8 adim ayni konuma gelir
    if shift == 0:
        return value
    return ((value >> shift) | (value << (8 - shift))) & 0xFF


def disassemble(ir: int) -> str:
    """4 onaltilik basamaklik IR komutunu okunabilir metne cevirir."""
    ir &= 0xFFFF
    op = (ir >> 12) & 0xF
    r = (ir >> 8) & 0xF
    s = (ir >> 4) & 0xF
    t = ir & 0xF
    xy = ir & 0xFF

    if op == 0x4:
        return f"MOVE R{r:X}<-R{s:X}"
    if op == 0x5:
        return f"ADD R{r:X}<-R{s:X}+R{t:X}"
    if op == 0x6:
        return f"FADD R{r:X}<-R{s:X}+R{t:X}"
    if op == 0x7:
        return f"OR R{r:X}<-R{s:X}|R{t:X}"
    if op == 0x8:
        return f"AND R{r:X}<-R{s:X}&R{t:X}"
    if op == 0x9:
        return f"XOR R{r:X}<-R{s:X}^R{t:X}"
    if op == 0xA:
        return f"ROT R{r:X} right {ir & 0xF:X}"
    if op == 0xB:
        return f"JMP {xy:02X} if R{r:X}==R0"
    if op == 0xC:
        return "HALT"
    return f"OP_{op:X} {ir & 0x0FFF:03X}"


class CPU:
    def __init__(self, start_pc: int = 0x00):
        self.registers = [0] * 16          # R0..RF (her biri 1 bayt / 8-bit)
        self.pc = start_pc & 0xFF           # 1 bayt program sayaci
        self.ir = 0x0000                    # 2 bayt komut yazmaci
        self.steps = 0
        self.halted = False
        self.stop_reason = None

    def step(self, memory) -> dict:
        """Tek bir getir-coz-yurut adimi calistirir ve adim ozeti dondurur."""
        if self.halted:
            return {"stopped": True, "reason": self.stop_reason}

        if self.steps >= MAX_STEPS:
            self.halted = True
            self.stop_reason = f"STEP LIMIT REACHED at PC={self.pc:02X}"
            return {"stopped": True, "reason": self.stop_reason}

        step_pc = self.pc
        next_addr = (step_pc + 1) & 0xFF

        # (a) PC ve PC+1 adreslerindeki 2 bayti IR'ye al
        hi = memory.read(step_pc) & 0xFF
        lo = memory.read(next_addr) & 0xFF
        self.ir = (hi << 8) | lo

        # (b) PC'ye 2 ekle (1 bayt oldugu icin FE + 2 -> 00)
        self.pc = (step_pc + 2) & 0xFF
        self.steps += 1

        # (c) IR'yi coz ve yurut
        op = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        s = (self.ir >> 4) & 0xF
        t = self.ir & 0xF
        x = self.ir & 0xF
        xy = self.ir & 0xFF

        asm = disassemble(self.ir)
        change_note = ""

        if op == 0x4:
            # R yazmacini S yazmacina kopyala (40RS -> R = S)
            val = self.registers[s] & 0xFF
            self.registers[r] = val
            change_note = f"R{r:X}={val:02X}"

        elif op == 0x5:
            # S + T ikiye tumleyen tam sayi toplama (dusuk 8 bit tutulur)
            a_signed = to_signed_8bit(self.registers[s])
            b_signed = to_signed_8bit(self.registers[t])
            total_signed = a_signed + b_signed
            overflow = total_signed < -128 or total_signed > 127

            res_u8 = to_unsigned_8bit(self.registers[s] + self.registers[t])
            self.registers[r] = res_u8
            change_note = f"R{r:X}={res_u8:02X}"
            if overflow:
                change_note += " (signed overflow)"

        elif op == 0x7:
            res = (self.registers[s] | self.registers[t]) & 0xFF
            self.registers[r] = res
            change_note = f"R{r:X}={res:02X}"

        elif op == 0x8:
            res = (self.registers[s] & self.registers[t]) & 0xFF
            self.registers[r] = res
            change_note = f"R{r:X}={res:02X}"

        elif op == 0x9:
            res = (self.registers[s] ^ self.registers[t]) & 0xFF
            self.registers[r] = res
            change_note = f"R{r:X}={res:02X}"

        elif op == 0xA:
            res = rotate_right_8bit(self.registers[r], x)
            self.registers[r] = res
            change_note = f"R{r:X}={res:02X}"

        elif op == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy
                change_note = f"PC={self.pc:02X}"
            else:
                change_note = "no jump"

        elif op == 0xC:
            # C000 (veya Cxxx) komutu programi durdurur; PC sifirlanmaz
            self.halted = True
            self.stop_reason = f"HALT at PC={step_pc:02X}"
            change_note = self.stop_reason

        else:
            # Rol A (1,2,3,D,E,F) ve Rol C (6) komutlari burada entegre edilecek;
            # tanimlanmamis islem kodlarinda:
            self.halted = True
            self.stop_reason = f"INVALID INSTRUCTION at PC={step_pc:02X}"
            change_note = self.stop_reason

        return {
            "stopped": self.halted,
            "reason": self.stop_reason,
            "step": self.steps,
            "pc": step_pc,
            "ir": self.ir,
            "asm": asm,
            "change": change_note,
        }
    def run(self, memory, max_steps: int = MAX_STEPS) -> list[dict]:
        history: list[dict] = []
        while not self.halted:
            if self.steps >= max_steps:
                self.halted = True
                self.stop_reason = f"STEP LIMIT REACHED at PC={self.pc:02X}"
                break
            info = self.step(memory)
            history.append(info)
        return history

if __name__ == "__main__":
    from memory import Memory

    mem = Memory()
    cpu = CPU(start_pc=0x00)

    cpu.registers[0] = 0x00
    cpu.registers[1] = 0x0F
    cpu.registers[2] = 0x33

    program = [
        (0x00, 0x73), (0x01, 0x12),
        (0x02, 0x84), (0x03, 0x12),
        (0x04, 0x95), (0x05, 0x12),
        (0x06, 0xB0), (0x07, 0x0A),
        (0x08, 0x51), (0x09, 0x12),
        (0x0A, 0xC0), (0x0B, 0x00),
    ]
    for addr, byte_val in program:
        mem.write(addr, byte_val)

    logs = cpu.run(mem)
    for item in logs:
        print(item)

    print("R1 (atlanmalıydı):", hex(cpu.registers[1]))
    print("R3 (OR):", hex(cpu.registers[3]))
    print("R4 (AND):", hex(cpu.registers[4]))
    print("R5 (XOR):", hex(cpu.registers[5]))
    print("Durma sebebi:", cpu.stop_reason)
>>>>>>> 5a80f8bab4a41bee6002223255c5270126b3f3b5
from memory import Memory
from float8 import float8_add, float8_to_float, FloatOverflowError


def to_signed8(val: int) -> int:
    val &= 0xFF
    return val - 256 if val >= 128 else val


def rotate_right8(val: int, count: int) -> int:
    val &= 0xFF
    count %= 8
    return ((val >> count) | (val << (8 - count))) & 0xFF


class CPU:
    MAX_STEPS = 1000

    def __init__(self, memory: Memory, start_pc: int = 0x00):
        self.mem = memory
        self.reg = [0] * 16
        self.pc = start_pc & 0xFF
        self.ir = 0x0000
        self.outputs: list[str] = []
        self.traces: list[tuple[int, int, int, str, str]] = []
        self.stop_reason = ""
        self.stop_pc = self.pc
        self.steps = 0

    def run(self) -> None:
        while True:
            if self.steps >= self.MAX_STEPS:
                self.stop_reason = f"STEP LIMIT REACHED at PC {self.pc:02X} after {self.steps} steps"
                break

            current_pc = self.pc
            high_byte = self.mem.read(current_pc)
            low_byte = self.mem.read((current_pc + 1) & 0xFF)
            self.ir = (high_byte << 8) | low_byte

            # Kural 2: PC'ye 2 ekle, sonra komutu çalıştır
            self.pc = (current_pc + 2) & 0xFF
            self.steps += 1

            opcode = (self.ir >> 12) & 0x0F
            r = (self.ir >> 8) & 0x0F
            s = (self.ir >> 4) & 0x0F
            t = self.ir & 0x0F
            xy = self.ir & 0xFF

            asm = ""
            effect = ""
            halted = False

            if opcode == 0x1:  # LOAD RXY (bellekten)
                val = self.mem.read(xy)
                self.reg[r] = val
                asm = f"LOAD R{r:X} <- [{xy:02X}]"
                effect = f"R{r:X}={val:02X}"

            elif opcode == 0x2:  # LOAD RXY (anlık değer)
                self.reg[r] = xy
                asm = f"LOAD R{r:X} <- {xy:02X}"
                effect = f"R{r:X}={xy:02X}"

            elif opcode == 0x3:  # STORE RXY
                val = self.reg[r]
                self.mem.write(xy, val)
                asm = f"STORE [{xy:02X}] <- R{r:X}"
                effect = f"[{xy:02X}]={val:02X}"

            elif opcode == 0x4:  # MOVE ORS (R -> S)
                val = self.reg[s]
                self.reg[t] = val
                asm = f"MOVE R{t:X} <- R{s:X}"
                effect = f"R{t:X}={val:02X}"

            elif opcode == 0x5:  # ADD RST (ikiye tümleyen)
                s_signed = to_signed8(self.reg[s])
                t_signed = to_signed8(self.reg[t])
                raw_sum = s_signed + t_signed
                res = (self.reg[s] + self.reg[t]) & 0xFF
                self.reg[r] = res
                asm = f"ADD R{r:X} <- R{s:X} + R{t:X}"
                if raw_sum < -128 or raw_sum > 127:
                    effect = f"R{r:X}={res:02X} (OVERFLOW)"
                else:
                    effect = f"R{r:X}={res:02X}"

            elif opcode == 0x6:  # ADD RST (8-bit float)
                asm = f"FADD R{r:X} <- R{s:X} + R{t:X}"
                try:
                    res = float8_add(self.reg[s], self.reg[t])
                    self.reg[r] = res
                    effect = f"R{r:X}={res:02X}"
                except FloatOverflowError:
                    effect = "FLOAT OVERFLOW"
                    self.traces.append((self.steps, current_pc, self.ir, asm, effect))
                    self.stop_reason = f"FLOAT OVERFLOW at PC {current_pc:02X} after {self.steps} steps"
                    break

            elif opcode == 0x7:  # OR RST
                res = (self.reg[s] | self.reg[t]) & 0xFF
                self.reg[r] = res
                asm = f"OR R{r:X} <- R{s:X} | R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif opcode == 0x8:  # AND RST
                res = (self.reg[s] & self.reg[t]) & 0xFF
                self.reg[r] = res
                asm = f"AND R{r:X} <- R{s:X} & R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif opcode == 0x9:  # XOR RST
                res = (self.reg[s] ^ self.reg[t]) & 0xFF
                self.reg[r] = res
                asm = f"XOR R{r:X} <- R{s:X} ^ R{t:X}"
                effect = f"R{r:X}={res:02X}"

            elif opcode == 0xA:  # ROTATE ROX
                res = rotate_right8(self.reg[r], t)
                self.reg[r] = res
                asm = f"ROT R{r:X}, {t:X}"
                effect = f"R{r:X}={res:02X}"

            elif opcode == 0xB:  # JUMP RXY
                asm = f"JUMP {xy:02X} if R{r:X}==R0"
                if self.reg[r] == self.reg[0]:
                    self.pc = xy
                    effect = f"PC={xy:02X}"
                else:
                    effect = "no jump"

            elif opcode == 0xC:  # HALT
                asm = "HALT"
                effect = ""
                self.traces.append((self.steps, current_pc, self.ir, asm, effect))
                self.stop_reason = f"HALT at PC {current_pc:02X} after {self.steps} steps"
                halted = True
                break

            elif opcode == 0xD:  # LOAD INDIRECT ROS (R <- [S])
                addr = self.reg[t]
                val = self.mem.read(addr)
                self.reg[r] = val
                asm = f"LOAD R{r:X} <- [R{t:X}]"
                effect = f"R{r:X}={val:02X}"

            elif opcode == 0xE:  # STORE INDIRECT ROS ([S] <- R)
                addr = self.reg[t]
                val = self.reg[r]
                self.mem.write(addr, val)
                asm = f"STORE [R{t:X}] <- R{r:X}"
                effect = f"[{addr:02X}]={val:02X}"

            elif opcode == 0xF:  # OUTPUT ROX
                val = self.reg[r]
                if t == 0:
                    out_str = f"{val:02X}"
                    mode_desc = "hex"
                elif t == 1:
                    out_str = f"{to_signed8(val)}"
                    mode_desc = "signed"
                elif t == 2:
                    out_str = chr(val)
                    mode_desc = "char"
                elif t == 3:
                    fval = float8_to_float(val)
                    out_str = f"{fval:g}"
                    mode_desc = "float"
                else:
                    asm = f"INVALID ({self.ir:04X})"
                    effect = "INVALID INSTRUCTION"
                    self.traces.append((self.steps, current_pc, self.ir, asm, effect))
                    self.stop_reason = f"INVALID INSTRUCTION at PC {current_pc:02X} after {self.steps} steps"
                    break

                self.outputs.append(out_str)
                asm = f"OUT R{r:X} as {mode_desc}"
                effect = f"output: {out_str}"

            else:  # Geçersiz işlem kodu (0)
                asm = f"INVALID ({self.ir:04X})"
                effect = "INVALID INSTRUCTION"
                self.traces.append((self.steps, current_pc, self.ir, asm, effect))
                self.stop_reason = f"INVALID INSTRUCTION at PC {current_pc:02X} after {self.steps} steps"
                break

            self.traces.append((self.steps, current_pc, self.ir, asm, effect))