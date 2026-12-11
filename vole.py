import argparse
import sys

from cpu import CPU, to_signed_8bit
from memory import Memory, is_valid_hex


class VoleRunnerCPU(CPU):
    """
    Arkadaşının CPU sınıfıyla uyumlu çalışır.
    CPU henüz 1, 2, 3, D, E, F komutlarını işlemiyorsa bu katman devreye girer;
    CPU bu işlem kodlarını kendisi işlediğinde doğrudan CPU'nun sonucu kullanılır.
    """

    def __init__(self, start_pc: int = 0x00) -> None:
        super().__init__(start_pc=start_pc)
        self.outputs: list[str] = []

    def _format_float8_display(self, byte_val: int) -> str:
        """F komutunda X=3 için 8-bit kayan nokta değerini metne çevirir."""
        b = byte_val & 0xFF
        if b == 0:
            return "0"
        sign = -1.0 if ((b >> 7) & 1) else 1.0
        exp = ((b >> 4) & 0x7) - 4
        mant = (b & 0xF) / 16.0
        val = sign * mant * (2.0 ** exp)
        return f"{val:g}"

    def step(self, memory: Memory) -> dict:
        if self.halted:
            return {
                "stopped": True,
                "reason": self.stop_reason,
                "step": self.steps,
                "pc": self.pc,
                "ir": self.ir,
                "asm": "",
                "change": "",
            }

        # Komutu çözmeden önce mevcut durumu sakla
        prev_pc = self.pc
        prev_steps = self.steps
        peek_hi = memory.read_byte(prev_pc)
        peek_lo = memory.read_byte((prev_pc + 1) & 0xFF)
        peek_ir = (peek_hi << 8) | peek_lo
        op = (peek_ir >> 12) & 0xF
        r = (peek_ir >> 8) & 0xF
        s = (peek_ir >> 4) & 0xF
        t = peek_ir & 0xF
        x = peek_ir & 0xF
        xy = peek_ir & 0xFF

        result = super().step(memory)

        # Arkadaşının CPU'su bu op'u tanıdıysa (ör. 4,5,7,8,9,A,B,C veya sonradan eklenenler)
        if op not in (0x1, 0x2, 0x3, 0xD, 0xE, 0xF):
            return result

        # CPU henüz bu op'u tanımayıp INVALID INSTRUCTION döndürdüyse burada işle
        if result.get("reason", "").startswith("INVALID INSTRUCTION"):
            self.halted = False
            self.stop_reason = None

            if op == 0x1:  # LOAD R <- [XY]
                val = memory.read_byte(xy)
                self.registers[r] = val
                asm = f"LOAD R{r:X}<-[{xy:02X}]"
                change = f"R{r:X}={val:02X}"

            elif op == 0x2:  # LOAD R <- XY
                self.registers[r] = xy
                asm = f"LOAD R{r:X}<-{xy:02X}"
                change = f"R{r:X}={xy:02X}"

            elif op == 0x3:  # STORE [XY] <- R
                val = self.registers[r] & 0xFF
                memory.write_byte(xy, val)
                asm = f"STORE [{xy:02X}]<-R{r:X}"
                change = f"[{xy:02X}]={val:02X}"

            elif op == 0xD:  # LOAD R <- [S]
                addr = self.registers[s] & 0xFF
                val = memory.read_byte(addr)
                self.registers[r] = val
                asm = f"LOAD R{r:X}<-[R{s:X}]"
                change = f"R{r:X}={val:02X}"

            elif op == 0xE:  # STORE [S] <- R
                addr = self.registers[s] & 0xFF
                val = self.registers[r] & 0xFF
                memory.write_byte(addr, val)
                asm = f"STORE [R{s:X}]<-R{r:X}"
                change = f"[{addr:02X}]={val:02X}"

            elif op == 0xF:  # OUTPUT R mode X
                val = self.registers[r] & 0xFF
                if x == 0:
                    out_text = f"{val:02X}"
                    mode_name = "hex"
                elif x == 1:
                    out_text = f"{to_signed_8bit(val)}"
                    mode_name = "signed"
                elif x == 2:
                    out_text = chr(val)
                    mode_name = "char"
                elif x == 3:
                    out_text = self._format_float8_display(val)
                    mode_name = "float"
                else:
                    self.halted = True
                    self.stop_reason = f"INVALID INSTRUCTION at PC={prev_pc:02X}"
                    return {
                        "stopped": True,
                        "reason": self.stop_reason,
                        "step": prev_steps + 1,
                        "pc": prev_pc,
                        "ir": peek_ir,
                        "asm": f"OP_F {peek_ir & 0x0FFF:03X}",
                        "change": self.stop_reason,
                    }

                self.outputs.append(out_text)
                asm = f"OUT R{r:X}({mode_name})"
                change = f"output={out_text}"

            return {
                "stopped": self.halted,
                "reason": self.stop_reason,
                "step": prev_steps + 1,
                "pc": prev_pc,
                "ir": peek_ir,
                "asm": asm,
                "change": change,
            }

        return result


def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Vole Machine Simulator")
    parser.add_argument("program", help="Path to machine language program file")
    parser.add_argument("--trace", action="store_true", help="Print execution trace per step")
    parser.add_argument("--start", default="00", help="Start address in hex (00..FF)")
    return parser.parse_args()


def print_final_state(cpu: VoleRunnerCPU, memory: Memory) -> None:
    print("FINAL STATE:")
    reason = cpu.stop_reason if cpu.stop_reason else f"STOPPED at PC={cpu.pc:02X}"
    print(f"{reason} (steps={cpu.steps})")

    row_0_7 = " ".join(f"R{i:X}={cpu.registers[i]:02X}" for i in range(8))
    row_8_f = " ".join(f"R{i:X}={cpu.registers[i]:02X}" for i in range(8, 16))
    print(row_0_7)
    print(row_8_f)

    changed = memory.get_changed_cells()
    if not changed:
        print("Changed memory: none")
    else:
        changed_text = " ".join(f"[{addr:02X}]={val:02X}" for addr, val in changed)
        print(f"Changed memory: {changed_text}")


def main() -> None:
    args = parse_cli_args()

    start_str = args.start.strip()
    if len(start_str) != 2 or not is_valid_hex(start_str):
        print("LOAD ERRORS:")
        print(f"Invalid --start address '{args.start}'")
        print("1 error(s) found. Program not run.")
        sys.exit(1)

    start_pc = int(start_str, 16)

    memory = Memory()
    ok, errors = memory.load_file(args.program) if hasattr(memory, "load_file") else memory.load_program(args.program)
    if not ok:
        print("LOAD ERRORS:")
        for err in errors:
            print(err)
        print(f"{len(errors)} error(s) found. Program not run.")
        sys.exit(1)

    cpu = VoleRunnerCPU(start_pc=start_pc)
    trace_rows: list[dict] = []

    while not cpu.halted:
        info = cpu.step(memory)
        if info.get("asm"):
            trace_rows.append(info)
        if info.get("stopped") or cpu.halted:
            break

    # 1. OUTPUT
    if cpu.outputs:
        print("OUTPUT:")
        for line in cpu.outputs:
            print(line)

    # 2. TRACE (yalnızca --trace verildiğinde)
    if args.trace:
        print("TRACE:")
        for row in trace_rows:
            print(
                f"{row['step']} {row['pc']:02X} {row['ir']:04X} "
                f"{row['asm']} | {row['change']}"
            )

    # 3. FINAL STATE
    print_final_state(cpu, memory)


if __name__ == "__main__":
    main()

