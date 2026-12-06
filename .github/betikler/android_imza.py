"""Android imza anahtarını depodaki TAURI_SIGNING_PRIVATE_KEY gizli değerinden türetir.

Her derlemede aynı anahtar ve aynı sertifika çıkar; böylece yeni APK eskisinin üzerine
kurulabilir (Android yalnız aynı imzalı güncellemeyi kabul eder). Anahtar hiçbir yere
yazılmaz, yalnız derleme makinesinde geçici bir dosyada durur.
UYARI: TAURI_SIGNING_PRIVATE_KEY değişirse Android imzası da değişir; telefonlardaki
program yeni APK'yı kabul etmez. O gizli değer değiştirilmemelidir.

Kullanım: python android_imza.py <çıktı.p12>  ->  stdout'a parola yazar
"""
import datetime, hashlib, os, sys
from Crypto.PublicKey import RSA
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from cryptography.x509.oid import NameOID

tohum = hashlib.sha256(b"pdr-asistani-android-imza-v1|" + os.environ["TAURI_SIGNING_PRIVATE_KEY"].strip().encode()).digest()


class Akis:
    """Tohumdan belirlenimci rastgele bayt akışı (SHAKE-256 sayaç kipinde)."""
    def __init__(self, t): self.t, self.n, self.tampon = t, 0, b""
    def __call__(self, adet):
        while len(self.tampon) < adet:
            self.tampon += hashlib.shake_256(self.t + self.n.to_bytes(8, "big")).digest(4096)
            self.n += 1
        cikti, self.tampon = self.tampon[:adet], self.tampon[adet:]
        return cikti


anahtar = serialization.load_pem_private_key(RSA.generate(3072, randfunc=Akis(tohum)).export_key(), None)
ad = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "PDR Asistani"), x509.NameAttribute(NameOID.COUNTRY_NAME, "TR")])
sertifika = (
    x509.CertificateBuilder()
    .subject_name(ad).issuer_name(ad)
    .public_key(anahtar.public_key())
    .serial_number(int.from_bytes(tohum[:8], "big"))
    .not_valid_before(datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc))
    .not_valid_after(datetime.datetime(2076, 1, 1, tzinfo=datetime.timezone.utc))
    .sign(anahtar, hashes.SHA256())  # PKCS#1 v1.5: imza da belirlenimci
)
parola = hashlib.sha256(tohum + b"parola").hexdigest()[:32]
sifre = (serialization.PrivateFormat.PKCS12.encryption_builder().kdf_rounds(50000)
         .key_cert_algorithm(pkcs12.PBES.PBESv1SHA1And3KeyTripleDESCBC).hmac_hash(hashes.SHA1()).build(parola.encode()))
with open(sys.argv[1], "wb") as f:
    f.write(pkcs12.serialize_key_and_certificates(b"pdr", anahtar, sertifika, None, sifre))
print(parola)
print("Sertifika SHA-256:", hashlib.sha256(sertifika.public_bytes(serialization.Encoding.DER)).hexdigest(), file=sys.stderr)
