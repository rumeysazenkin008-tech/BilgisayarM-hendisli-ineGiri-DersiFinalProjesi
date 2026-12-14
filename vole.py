# import sys
# import argparse
# from memory import Memory, is_valid_hex
# from cpu import CPU


# def parse_args():
#     parser = argparse.ArgumentParser(description="Vole Machine Simulator")
#     parser.add_argument("program", help="Path to machine language program file")
#     parser.add_argument("--trace", action="store_true", help="Print step-by-step execution trace")
#     parser.add_argument("--start", default="00", help="Starting PC address in hex (default: 00)")
#     return parser.parse_args()


# def main():
#     args = parse_args()

#     if len(args.start) != 2 or not is_valid_hex(args.start):
#         print(f"ERROR: Invalid --start address '{args.start}'")
#         sys.exit(1)

#     start_pc = int(args.start, 16)

#     mem = Memory()
#     ok, errors = mem.load_file(args.program)
#     if not ok:
#         print("LOAD ERRORS:")
#         for err in errors:
#             print(err)
#         print(f"{len(errors)} error(s) found. Program not run.")
#         sys.exit(1)

#     cpu = CPU(mem, start_pc=start_pc)
#     cpu.run()

#     # 1. OUTPUT
#     if cpu.outputs:
#         print("OUTPUT:")
#         for line in cpu.outputs:
#             print(line)

#     # 2. TRACE (yalnızca --trace varsa)
#     if args.trace:
#         print("TRACE:")
#         print(f"{'STEP':<5} {'PC':<4} {'IR':<6} {'INSTRUCTION':<22} EFFECT")
#         for step, pc, ir, asm, effect in cpu.traces:
#             print(f"{step:<5} {pc:02X}   {ir:04X}   {asm:<22} {effect}")

#     # 3. FINAL STATE
#     print("FINAL STATE:")
#     print(cpu.stop_reason)

#     row1 = " ".join(f"R{i:X}={cpu.reg[i]:02X}" for i in range(8))
#     row2 = " ".join(f"R{i:X}={cpu.reg[i]:02X}" for i in range(8, 16))
#     print(row1)
#     print(row2)

#     changed = mem.get_changed_cells()
#     if not changed:
#         print("Changed memory: none")
#     else:
#         changed_str = " ".join(f"[{addr:02X}]={val:02X}" for addr, val in changed)
#         print(f"Changed memory: {changed_str}")


# if __name__ == "__main__":
#     main()

import sys
import argparse
from memory import Memory, is_valid_hex
from cpu import CPU


def parse_args():
    parser = argparse.ArgumentParser(description="Vole Machine Simulator")
    parser.add_argument("program", help="Path to machine language program file")
    parser.add_argument("--trace", action="store_true", help="Print step-by-step execution trace")
    parser.add_argument("--start", default="00", help="Starting PC address in hex (default: 00)")
    return parser.parse_args()


def main():
    args = parse_args()

    if len(args.start) != 2 or not is_valid_hex(args.start):
        print(f"ERROR: Invalid --start address '{args.start}'")
        sys.exit(1)

    start_pc = int(args.start, 16)

    mem = Memory()
    ok, errors = mem.load_file(args.program)
    if not ok:
        print("LOAD ERRORS:")
        for err in errors:
            print(err)
        print(f"{len(errors)} error(s) found. Program not run.")
        sys.exit(1)

    cpu = CPU(mem, start_pc=start_pc)
    cpu.run()

    # 1. TRACE (yalnızca --trace varsa)
    if args.trace:
        print("TRACE:")
        print(f"{'STEP':<5} {'PC':<4} {'IR':<6} {'INSTRUCTION':<22} EFFECT")
        for step, pc, ir, asm, effect in cpu.traces:
            eff_text = effect if effect else ("HALT" if asm.strip().startswith("HALT") else "")
            print(f"{step:<5} {pc:02X}   {ir:04X}   {asm:<22} {eff_text}")

    # 2. OUTPUT
    if cpu.outputs:
        print("OUTPUT:")
        for line in cpu.outputs:
            print(line)

    # 3. FINAL STATE
    print("FINAL STATE:")
    print(cpu.stop_reason)

    row1 = " ".join(f"R{i:X}={cpu.reg[i]:02X}" for i in range(8))
    row2 = " ".join(f"R{i:X}={cpu.reg[i]:02X}" for i in range(8, 16))
    print(row1)
    print(row2)

    changed = mem.get_changed_cells()
    if not changed:
        print("Changed memory: none")
    else:
        changed_str = " ".join(f"[{addr:02X}]={val:02X}" for addr, val in changed)
        print(f"Changed memory: {changed_str}")


if __name__ == "__main__":
    main()
