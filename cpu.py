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