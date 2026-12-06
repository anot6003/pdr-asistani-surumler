# PDR Asistanı – sürümler

Rehber öğretmenler için PDR Asistanı programının kurulum dosyaları burada yayınlanır.
En yeni sürüm: **Releases** bölümü (sağ tarafta).

- **Windows:** `..._x64-setup.exe`
- **Mac:** `..._aarch64.dmg` (Apple Silicon) ya da `..._x64.dmg` (Intel)
- **Android:** `..._android.apk` (64 bit telefonlar)

Windows ve Mac'te program yeni sürümü kendisi bulur ve günceller. Android'de yeni sürüm çıkınca
uyarı verir; "İndir ve kur" ile güncellenir. Güncellemeler imzalıdır.

Derleme ve yayın iş akışları: `.github/workflows/yayinla.yml` (Windows + Mac + Android) ve
`.github/workflows/android.yml` (yalnız APK).
Öğrenci kayıtları yalnızca kurulu olduğu cihazda tutulur, buraya gönderilmez.
