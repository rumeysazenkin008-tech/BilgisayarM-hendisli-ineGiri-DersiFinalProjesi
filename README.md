<!-- Vole Makinesi Simülatörü (BIL101)

İstanbul Sağlık ve Teknoloji Üniversitesi (İSTÜN) Bilgisayar Mühendisliği Bölümü BIL101 Bilgisayar Mühendisliğine Giriş dersi dönem projesi kapsamında geliştirilen Vole makinesi simülatörü.



Dosya Yapısı

memory.py: 256 baytlık bellek yapısı (00-FF), program dosyası yükleyicisi ve satır bazlı hata kontrolü
vole.py: Komut satırı arayüzü (--trace, --start), yürütme akışı ve OUTPUT / TRACE / FINAL STATE çıktıları
cpu.py: Yazmaçlar (R0-RF), PC, IR, getir-çöz-yürüt döngüsü, ters çevirici (disassembler) ve işlem kodları
float8.py: 8-bit kayan nokta (excess-4) aritmetiği ve 6 işlem kodu
tests/: Örnek programlar, üye testleri ve otomatik test çalıştırıcı (run_tests.py)



Ekip Rolleri

Rol A (Bellek ve Yükleyici): memory.py, vole.py
Rol B (CPU Çekirdeği): cpu.py
Rol C (Kayan Nokta ve Test): float8.py, tests/



Kullanım

Programı çalıştırmak için:
bash
python vole.py program.txt

İzleme (--trace) ve başlangıç adresi (--start XY) seçenekleriyle çalıştırmak için:
python vole.py program.txt --trace --start 00

Otomatik  
python tests/run_tests.py -->





# Vole Makinesi Simülatörü (BIL101)

İstanbul Sağlık ve Teknoloji Üniversitesi (İSTÜN) Bilgisayar Mühendisliği Bölümü BIL101 Bilgisayar Mühendisliğine Giriş dersi dönem projesi kapsamında geliştirilen Vole Makinesi Simülatörü.

## Dosya Yapısı

- `memory.py`: 256 baytlık bellek yapısı (00–FF), program dosyası yükleyicisi ve satır bazlı hata kontrolü.
- `vole.py`: Komut satırı arayüzü (`--trace`, `--start`), yürütme akışı ve OUTPUT / TRACE / FINAL STATE çıktıları.
- `cpu.py`: Yazmaçlar (R0–RF), PC, IR, getir-çöz-yürüt döngüsü, ters çevirici (disassembler) ve işlem kodları.
- `float8.py`: 8-bit kayan nokta (excess-4) aritmetiği ve ilgili işlemler.
- `tests/`: Örnek programlar, test dosyaları ve otomatik test çalıştırıcısı (`run_tests.py`).

## Ekip Rolleri

- **Rol A (Bellek ve Yükleyici):** `memory.py`, `vole.py`
- **Rol B (CPU Çekirdeği):** `cpu.py`
- **Rol C (Kayan Nokta ve Test):** `float8.py`, `tests/`

## Kurulum ve Çalıştırma

Komutlar proje ana dizininde (README.md dosyasının bulunduğu klasörde) çalıştırılmalıdır.

### 1. Program Çalıştırma

Bir program dosyasını çalıştırmak için:

```bash
python vole.py program.txt
```

**Not:** `program.txt` örnek bir dosya adıdır. Proje ana dizininde böyle bir dosya bulunmuyorsa mevcut test dosyalarından biri kullanılmalıdır.

Örnek:

```bash
python vole.py tests/test1_add.txt
```

### 2. İzleme Modunda Çalıştırma (TRACE)

Programın komutlarını adım adım görmek için `--trace` seçeneği kullanılır.

```bash
python vole.py tests/test1_add.txt --trace
```

Belirli bir başlangıç adresinden çalıştırmak için `--start` seçeneği eklenir:

```bash
python vole.py tests/test1_add.txt --trace --start 00
```

### 3. Otomatik Testleri Çalıştırma

Projede bulunan bütün otomatik testleri çalıştırmak için:

```bash
python tests/run_tests.py
```

Testler başarılı olduğunda aşağıdaki gibi bir sonuç görülür:

```text
[PASS] test1_add.txt
[PASS] test2_float_modes.txt
[PASS] test3_indirect_de.txt
[PASS] test4_self_modify.txt
[PASS] test5_overflow_step.txt
[PASS] test6_errors.txt

Result: 6/6 tests passed.
```

### 4. Tek Bir Testi Çalıştırma

Test dosyalarını ayrı ayrı çalıştırmak için:

```bash
python vole.py tests/test1_add.txt
python vole.py tests/test2_float_modes.txt
python vole.py tests/test3_indirect_de.txt
python vole.py tests/test4_self_modify.txt
python vole.py tests/test5_overflow_step.txt
python vole.py tests/test6_errors.txt
```

## Önemli Hatırlatma

- Komutlar çalıştırılırken terminalin proje ana dizininde olduğundan emin olunmalıdır.
- Test dosyaları `tests/` klasöründe bulunmaktadır.
- `program.txt` dosyası proje ana dizininde bulunmadığı için doğrudan `python vole.py program.txt` komutu kullanılırsa dosya bulunamadı hatası alınabilir.
- Tüm otomatik testleri kontrol etmek için `python tests/run_tests.py` komutu kullanılmalıdır.
