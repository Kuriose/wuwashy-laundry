from dataclasses import dataclass


def rupiah(n):
    return f'{n:,}'.replace(',', '.')


@dataclass(frozen=True)
class Layanan:
    """Satu baris katalog layanan laundry.

    OOP - Enkapsulasi: representasi data layanan (dulu dict mentah) dibungkus di satu kelas dengan
    interface yang jelas, supaya pemanggil tidak perlu tahu/mengulang struktur field-nya sendiri.
    `frozen=True`: instance dibuat sekali saat modul di-import lalu dipakai bersama oleh semua
    request, jadi tidak boleh bisa diubah (mutasi oleh satu request akan memengaruhi semua request).
    """
    key: str
    nama: str
    harga: int
    jam: int
    satuan: str
    badge: str
    desc: str
    estimasi: str
    img: str

    @property
    def harga_fmt(self):
        return rupiah(self.harga)


@dataclass(frozen=True)
class Hadiah:
    """Satu baris katalog hadiah poin. Lihat catatan `Layanan` soal alasan `frozen=True`."""
    key: str
    nama: str
    poin: int
    warna: str
    jenis: str
    deskripsi: str

    @property
    def poin_fmt(self):
        return rupiah(self.poin)


SERVICES = [
    Layanan(key='reguler', jam=48, nama='Cuci Reguler', harga=7000, satuan='pcs', badge='',
            desc='Cuci basah, pengeringan, lipat rapi, dan pewangi premium untuk pakaian sehari-hari.',
            estimasi='Selesai dalam 2 hari', img='layanan-reguler.jpg'),
    Layanan(key='express', jam=6, nama='Cuci Express', harga=12000, satuan='pcs', badge='TERPOPULER',
            desc='Layanan kilat super cepat untuk kebutuhan mendadak Anda. Pakaian bersih wangi hari ini juga!',
            estimasi='Selesai dalam 6 jam', img='layanan-express.jpg'),
    Layanan(key='dry', jam=72, nama='Dry Cleaning', harga=25000, satuan='pcs', badge='',
            desc='Perawatan khusus jas, kebaya, gaun, atau bahan sensitif lainnya dengan teknik profesional.',
            estimasi='Selesai dalam 3 hari', img='layanan-dry.jpg'),
    Layanan(key='setrika', jam=24, nama='Setrika Saja', harga=5000, satuan='pcs', badge='',
            desc='Pakaian kusut Anda akan langsung licin rapi dengan setrika uap modern kami.',
            estimasi='Selesai dalam 1 hari', img='layanan-setrika.jpg'),
]


LAYANAN = {s.key: s for s in SERVICES}


def layanan_dari(kode):
    """Layanan terdaftar untuk `kode`, atau Layanan "dummy" aman bila kode sudah tidak ada di katalog
    (mis. data pesanan lama memakai layanan yang sudah dihapus dari SERVICES).

    OOP - Enkapsulasi (pola Null Object): pemanggil (models.py) tidak perlu tahu "bagaimana" fallback-nya,
    cukup panggil `layanan_dari(kode).field` dan selalu dapat objek yang valid, tanpa risiko KeyError.
    """
    return LAYANAN.get(kode) or Layanan(
        key=kode, nama=kode, harga=0, jam=48, satuan='pcs',
        badge='', desc='', estimasi='', img='',
    )


CHOICES = [(s.key, f"{s.nama} (Rp {s.harga_fmt}/{s.satuan})") for s in SERVICES]


# Setiap kelipatan Rp1.000 dari total pesanan yang selesai = 1 poin (sesuai desain "Poin & hadiah").
RUPIAH_PER_POIN = 1000


def hitung_poin(total):
    return int(total) // RUPIAH_PER_POIN


def normalisasi_wa(nomor):
    """'0812-3456-7890', '+62 812 3456 7890', '62812...' -> '6281234567890' (digit saja, awalan 62).

    Mengembalikan '' bila bukan nomor yang masuk akal, supaya tidak pernah dipakai untuk mencocokkan akun.
    """
    digit = ''.join(c for c in str(nomor or '') if c.isdigit())
    if digit.startswith('0'):
        digit = '62' + digit[1:]
    elif digit.startswith('8'):
        digit = '62' + digit
    return digit if digit.startswith('62') and 10 <= len(digit) <= 16 else ''


def wa_lokal(nomor):
    """Nomor tersimpan -> tampilan lokal: 6281234567890 -> 0812 3456 7890."""
    n = str(nomor or '')
    if n.startswith('62'):
        n = '0' + n[2:]
    return ' '.join(bagian for bagian in (n[:4], n[4:8], n[8:]) if bagian)


# Wilayah untuk form alamat (kota -> daftar kecamatan). Tambah kota baru cukup dengan menambah baris di sini.
PROVINSI = 'Kalimantan Timur'
WILAYAH = {
    'Samarinda': ['Loa Janan Ilir', 'Palaran', 'Samarinda Ilir', 'Samarinda Kota', 'Samarinda Seberang',
                  'Samarinda Ulu', 'Samarinda Utara', 'Sambutan', 'Sungai Kunjang', 'Sungai Pinang'],
    'Balikpapan': ['Balikpapan Barat', 'Balikpapan Kota', 'Balikpapan Selatan', 'Balikpapan Tengah',
                   'Balikpapan Timur', 'Balikpapan Utara'],
    'Bontang': ['Bontang Barat', 'Bontang Selatan', 'Bontang Utara'],
}
MAKS_ALAMAT = 10  # batas alamat tersimpan per akun


# Katalog hadiah (sesuai desain "Poin & hadiah"). WAJIB diurutkan dari poin terkecil: halaman hadiah, progres
# target, dan notifikasi hadiah mengandalkan urutan ini. 'warna' = kelas CSS gambar kartu (dashboard.css).
HADIAH = [
    Hadiah(key='voucher-5000', nama='Voucher Rp 5.000', poin=500, warna='biru',
           jenis='Voucher laundry', deskripsi='Potongan Rp 5.000 untuk satu pesanan laundry berikutnya.'),
    Hadiah(key='voucher-10000', nama='Voucher Rp 10.000', poin=1000, warna='lime',
           jenis='Voucher laundry', deskripsi='Potongan Rp 10.000 untuk satu pesanan laundry berikutnya.'),
    Hadiah(key='dana-10000', nama='Saldo DANA Rp 10.000', poin=1500, warna='dana',
           jenis='Saldo e-wallet', deskripsi='Saldo DANA Rp 10.000 dikirim ke nomor yang terdaftar di akunmu.'),
    Hadiah(key='gopay-10000', nama='Saldo GoPay Rp 10.000', poin=1500, warna='gopay',
           jenis='Saldo e-wallet', deskripsi='Saldo GoPay Rp 10.000 dikirim ke nomor yang terdaftar di akunmu.'),
    Hadiah(key='gratis-laundry', nama='Gratis Laundry 1x', poin=2000, warna='gratis',
           jenis='Gratis laundry', deskripsi='Satu kali cuci layanan Reguler gratis (maksimal 5 pcs).'),
    Hadiah(key='dana-25000', nama='Saldo DANA Rp 25.000', poin=3500, warna='dana',
           jenis='Saldo e-wallet', deskripsi='Saldo DANA Rp 25.000 dikirim ke nomor yang terdaftar di akunmu.'),
    Hadiah(key='gopay-25000', nama='Saldo GoPay Rp 25.000', poin=3500, warna='gopay',
           jenis='Saldo e-wallet', deskripsi='Saldo GoPay Rp 25.000 dikirim ke nomor yang terdaftar di akunmu.'),
]
