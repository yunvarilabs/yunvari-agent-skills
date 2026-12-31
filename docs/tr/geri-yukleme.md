# Format sonrası veya yeni bilgisayarda geri yükleme

[English](../en/restore.md)

## Önce: kurulumunu kaydet
```
./yas.ps1 export --out kurulum.json
```
Dosyada araçlar, skill'ler ve proje klasörleri yazar. Bunu yedeklerinle birlikte sakla (örneğin **özel** bir depoda). Proje kuralları, modeller ve `${PROJECTS}` gibi değişkenler için örnek: [`templates/restore/profile.example.json`](../../templates/restore/profile.example.json).

## Sonra: geri yükle
1. Git, Python ve kullandığın yapay zekâ araçlarını kur. Her aracı bir kez aç, giriş yap.
2. Kütüphaneyi indir. Eski sürümün aynısı için: `git clone --branch v0.2.0 https://github.com/YunvariLabs/yunvari-agent-skills`
3. Proje klasörlerini kendi yedeğinden yerine koy.
4. Önizle: `./restore.ps1 --profile kurulum.json --dry-run`
5. Yükle: `./restore.ps1 --profile kurulum.json --report rapor.md`
   Klasör yeri değiştiyse `--set PROJECTS=D:/yeni/yer` ekle. Başka araç için `--agent codex`.
6. `./yas.ps1 deps`; video skill'lerini kullanıyorsan `./yas.ps1 deps --install`.
7. `rapor.md` dosyasını oku. SKIPPED ve MISSING satırları seni bekliyor. Düzeltince komutu yeniden çalıştır; biten kısımlar değişmez.

## Kapsam dışı
Kaynak kod, medya, veritabanı, imzalama anahtarı, şifre ve araç ayarları. Bunların ayrı yedeği olmalı. Kaybolan Android imzalama anahtarını hiçbir betik geri getiremez.
