import os
import subprocess
import sys

SAMPLES = {
    "test1_add.txt": (
        "; adds 5 and 7, stores the sum at 80\n"
        "00: 2005\n02: 2107\n04: 5201\n06: 3280\n08: F201\n0A: C000\n",
        ["--trace"],
        "12",
    ),
    "test2_float_modes.txt": (
        "00: 2148\n02: 2258\n04: 6312\n06: F303\n08: F300\n"
        "0A: 2448\n0C: 2569\n0E: F402\n10: F502\n12: 26F6\n14: F601\n16: C000\n",
        [],
        "1.5\n5C\nH\ni\n-10",
    ),
    "test3_indirect_de.txt": (
        "; D and E indirect load/store test\n"
        "00: 2090\n02: 2141\n04: E100\n06: D200\n08: F202\n0A: C000\n",
        [],
        "A",
    ),
    "test4_self_modify.txt": (
        "; Self-modifying code: overwrites 06 with C0 (HALT)\n"
        "00: 20C0\n02: 3006\n04: 21FF\n06: 2111\n08: C000\n",
        ["--trace"],
        "HALT at PC 06",
    ),
    "test5_overflow_step.txt": (
        "; Signed overflow (127 + 1 = -128)\n"
        "00: 207F\n02: 2101\n04: 5201\n06: F201\n08: C000\n",
        ["--trace"],
        "-128",
    ),
    "test6_errors.txt": (
        "00: 2005\n04: 52G1\n06 3280\n08: C000\n",
        [],
        "2 error(s) found. Program not run.",
    ),
     "test7_float_normalize_trunc.txt": (
        "; Float: truncation (2.5 + 0.125 = 2.5), normalization right/left\n"
        "00: 216A\n02: 2228\n04: 6312\n06: F303\n08: F300\n"
        "0A: 2448\n0C: 2548\n0E: 6645\n10: F603\n12: F600\n"
        "14: 2758\n16: 28CC\n18: 6978\n1A: F903\n1C: F900\n1E: C000\n",
        [],
        "2.5\n6A\n1\n58\n0.25\n38",
    ),
    "test8_float_overflow.txt": (
        "; Float overflow: 4.0 + 4.0 = 8.0 -> exponent 4 -> FLOAT OVERFLOW\n"
        "00: 2178\n02: 2278\n04: 6312\n06: F303\n08: C000\n",
        ["--trace"],
        "FLOAT OVERFLOW at PC 04 after 3 steps",
    ),
    "test_role_a1_mem_io.txt": (
        "; Role A Test 1: 1/2/3 load-store, 1-byte data, and F output modes (X=0,1,2,3)\n"
        "00: 1180\n"          # R1 <- [80] (0x4D = 77 = 'M')
        "02: 3181\n"          # [81] <- R1
        "04: 1281\n"          # R2 <- [81]
        "06: F200\n"          # OUTPUT Hex: 4D
        "08: F201\n"          # OUTPUT Signed: 77
        "0A: F202\n"          # OUTPUT ASCII: M
        "0C: 1382\n"          # R3 <- [82] (0xF8 = -8)
        "0E: F301\n"          # OUTPUT Signed: -8
        "10: 1483\n"          # R4 <- [83] (0x58 = 1.0 float8)
        "12: F403\n"          # OUTPUT Float8: 1
        "14: C000\n"          # HALT
        "80: 4D\n"            # 1-byte data
        "82: F8\n"            # 1-byte signed negative data (-8)
        "83: 58\n",           # 1-byte float8 data (1.0)
        [],
        "4D\n77\nM\n-8\n1",
    ),
    "test_role_a2_start_wrap_de.txt": (
        "; Role A Test 2: --start XY, PC wrap-around (FE -> 00), D/E indirect access\n"
        "00: 224B\n"          # R2 <- 0x4B ('K')
        "02: E201\n"          # [R1] yani [95] <- R2
        "04: D301\n"          # R3 <- [R1] yani [95]
        "06: F302\n"          # OUTPUT ASCII: K
        "08: C000\n"          # HALT
        "FE: 2195\n",         # --start FE ile baslar: R1 <- 0x95, sonraki PC = 00 olur
        ["--start", "FE"],
        "K",
    ),
    "test_role_b_logic_jump.txt": (
        "; Role B Test: logic ops (OR/AND/XOR) and jump\n"
        "00: 200F\n"
        "02: 210F\n"
        "04: 2233\n"
        "06: 7312\n"
        "08: 8412\n"
        "0A: 9512\n"
        "0C: B010\n"
        "0E: 2112\n"
        "10: C000\n",
        [],
        "HALT",
    ),
    "test_role_b_add_twos.txt": (
        "; Role B Test: two's complement ADD with overflow\n"
        "00: 207F\n"
        "02: 2101\n"
        "04: 5201\n"
        "06: C000\n",
        [],
        "HALT",
    ),
}


def run_all():
    os.makedirs("tests", exist_ok=True)
    passed = 0
    for name, (content, flags, expected_sub) in SAMPLES.items():
        path = os.path.join("tests", name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        res = subprocess.run(
            [sys.executable, "vole.py", path] + flags,
            capture_output=True,
            text=True,
        )
        combined = res.stdout + res.stderr
        if expected_sub in combined:
            print(f"[PASS] {name}")
            passed += 1
        else:
            print(f"[FAIL] {name}\nOutput:\n{combined}")

    print(f"\nResult: {passed}/{len(SAMPLES)} tests passed.")


if __name__ == "__main__":
    run_all()