class FloatOverflowError(Exception):
    """Üs değeri 3'ü aştığında fırlatılan hata."""
    pass


def float8_add(b1: int, b2: int) -> int:
    """
    Brookshear Bölüm 1.7 formatında (1 bit işaret, 3 bit excess-4 üs, 4 bit mantis)
    iki 8-bit kayan noktalı sayıyı yalnızca bit düzeyinde işlemlerle toplar.
    Yuvarlama yapmaz, keser (truncation).
    """
    b1 &= 0xFF
    b2 &= 0xFF

    if b1 == 0:
        return b2
    if b2 == 0:
        return b1

    s1 = (b1 >> 7) & 1
    e1 = ((b1 >> 4) & 0x07) - 4
    m1 = b1 & 0x0F

    s2 = (b2 >> 7) & 1
    e2 = ((b2 >> 4) & 0x07) - 4
    m2 = b2 & 0x0F

    if m1 == 0:
        return b2
    if m2 == 0:
        return b1

    # Üsleri hizalamak ve hassasiyet kaybını önlemek için mantisi sola kaydır (guard bits)
    SHIFT = 8
    m1_ext = m1 << SHIFT
    m2_ext = m2 << SHIFT

    if e1 > e2:
        diff = e1 - e2
        m2_ext = m2_ext >> diff if diff < 16 else 0
        exp = e1
    elif e2 > e1:
        diff = e2 - e1
        m1_ext = m1_ext >> diff if diff < 16 else 0
        exp = e2
    else:
        exp = e1

    # İşaretli toplama
    val1 = -m1_ext if s1 else m1_ext
    val2 = -m2_ext if s2 else m2_ext
    res_val = val1 + val2

    if res_val == 0:
        return 0x00

    res_sign = 1 if res_val < 0 else 0
    abs_m = -res_val if res_val < 0 else res_val

    # Normalleştirme: Mantis üst sınırını (0x0F << SHIFT) aşıyorsa sağa kaydır
    max_norm = 0x0F << SHIFT
    min_norm = 0x08 << SHIFT

    while abs_m > max_norm:
        abs_m >>= 1
        exp += 1

    # Mantis normalize değilse (en sol bit 1 değilse) sola kaydır
    while abs_m < min_norm and abs_m > 0:
        abs_m <<= 1
        exp -= 1

    # Kesme (Truncation - yuvarlama yok)
    final_m = (abs_m >> SHIFT) & 0x0F

    if final_m == 0:
        return 0x00

    if exp > 3:
        raise FloatOverflowError("FLOAT OVERFLOW")
    if exp < -4:
        return 0x00

    biased_exp = (exp + 4) & 0x07
    return (res_sign << 7) | (biased_exp << 4) | final_m


def float8_to_float(byte: int) -> float:
    """F komutu X=3 olduğunda değeri yazdırmak için 8-bit deseni Python float'a çevirir."""
    byte &= 0xFF
    if byte == 0:
        return 0.0
    sign = -1.0 if ((byte >> 7) & 1) else 1.0
    exp = ((byte >> 4) & 0x07) - 4
    mantissa = (byte & 0x0F) / 16.0
    return sign * mantissa * (2.0 ** exp)