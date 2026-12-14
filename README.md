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





