# WuWashy Laundry -- Sistem Manajemen Laundry Berbasis Website

Aplikasi web layanan laundry berbasis **Django**. Pelanggan bisa memesan penjemputan laundry, memantau pesanan, dan mengumpulkan poin. Admin outlet mengelola pesanan lewat panel khusus.

> Repositori ini dibuat agar rekan tim dapat melihat dan memeriksa hasil pengerjaan. Panduan di bawah menjelaskan cara menjalankan aplikasi secara lokal.

## Fitur

- **Landing page**: beranda, tentang kami, layanan, dan outlet.
- **Booking**: bisa dilakukan tanpa login. Setelah dikirim, pengguna diarahkan ke WhatsApp admin dengan pesan yang sudah terisi.
- **Akun pelanggan (USER)**: daftar di `/signup/`, masuk dengan email dan password. Dashboard menampilkan ringkasan, daftar pesanan, serta poin dan hadiah.
- **Panel admin (ADMIN)**: dashboard statistik pesanan, daftar pesanan terbaru, dan halaman detail untuk mengubah status pesanan.
- **Sistem poin**: setiap Rp1.000 total pesanan = 1 poin. Poin masuk otomatis saat status pesanan menjadi `selesai` dan hanya dicatat satu kali per pesanan.
- **Akun saya** (`/akun/`): pelanggan mengubah nama, nama panggilan, WhatsApp, dan tanggal lahir. Email hanya bisa dibaca karena dipakai untuk login.
- **Alamat saya** (`/alamat/`): pelanggan menyimpan beberapa alamat (label, penerima, WhatsApp, kecamatan, kota, kode pos, catatan kurir). Satu alamat menjadi alamat utama, yang otomatis mengisi form booking dan tampil di kartu alamat Beranda, Pesanan saya, dan Akun saya. Daftar kota dan kecamatan ada di `WILAYAH` (`laundry/services.py`).
- **Riwayat pesanan** (`/riwayat/`): ringkasan (pesanan selesai, total transaksi, poin didapat), filter (nomor/layanan, periode, layanan), pembagian halaman, tombol Pesan lagi. Logikanya ada di `laundry/riwayat.py`.
- **Pencarian pesanan**: kolom cari di header dashboard pelanggan (`/cari/`) menemukan pesanan milik akun itu, semua status.
- **Tagihan di panel admin**: admin mengisi jumlah pakaian hasil hitung dan koreksi harga di halaman detail pesanan. Tagihan dikunci setelah poin diberikan.
- **Notifikasi** (`/notifikasi/`): setiap pesanan baru, perubahan status, poin masuk, dan hadiah yang sudah bisa ditukar otomatis membuat `Notifikasi` untuk pemilik akun. Halamannya punya filter (Semua, Belum dibaca, Pesanan, Poin & hadiah), pembagian halaman, tombol Tandai semua dibaca, dan titik biru di ikon lonceng header selama ada yang belum dibaca. Pembuatnya ada di `laundry/notifikasi.py` (tiap kelas menentukan ikon dan tautannya sendiri), logika halamannya di `laundry/kotak_notifikasi.py`.
- **Penautan pesanan ke akun**: akun yang sedang login diprioritaskan, lalu nomor WhatsApp yang cocok tepat satu akun, dan terakhir dicatat sebagai tamu.

## Teknologi

| Komponen | Keterangan |
|----------|------------|
| Bahasa | Python |
| Framework | Django 6.x |
| Database | SQLite (otomatis dibuat, tidak perlu instalasi tambahan) |
| Tampilan | Template Django, CSS, dan JavaScript bawaan (tanpa Node.js) |

## Prasyarat

Pastikan perangkat sudah memiliki:

- **Python 3.12 atau lebih baru**. Cek dengan `python --version` (di macOS/Linux bisa jadi `python3 --version`).
- **Git**.
- Koneksi internet saat instalasi dan saat membuka aplikasi. Font tampilan dimuat dari Google Fonts, sehingga tanpa internet font akan memakai font bawaan browser.

## Cara menjalankan secara lokal

### 1. Clone repositori

```bash
git clone https://github.com/<username>/<nama-repo>.git
cd <nama-repo>
```

> Ganti `<username>` dan `<nama-repo>` sesuai alamat repositori. Setelah `cd`, pastikan berada di folder yang berisi file `manage.py`. Jika `manage.py` ada di dalam subfolder (misalnya `wabby/`), masuk dulu ke folder tersebut.

### 2. Buat dan aktifkan virtual environment

Virtual environment menjaga paket proyek ini tidak bercampur dengan proyek lain.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Jika muncul galat soal *execution policy*, jalankan sekali: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu ulangi perintah aktivasi. Pengguna Command Prompt (CMD) cukup memakai `.venv\Scripts\activate.bat`.

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Jika berhasil, terminal menampilkan awalan `(.venv)`.

### 3. Pasang dependensi

```bash
pip install -r requirements.txt
```

### 4. Siapkan database

```bash
python manage.py migrate
```

Perintah ini membuat file `db.sqlite3` di folder proyek.

### 5. Isi data contoh

```bash
python manage.py seed_users      # membuat 1 akun pelanggan dan 1 akun admin untuk uji coba
python manage.py seed_pesanan    # opsional: 60 pesanan contoh agar dashboard admin terisi
python manage.py seed_demo_pesanan   # opsional: 5 pesanan contoh (satu per tahap) untuk akun uji; lihat bar progres di Beranda
```

Perintah seed ini hanya untuk pengembangan. `seed_demo_pesanan` aman dijalankan berulang kali (contoh lama diganti), mendukung `--status dijemput` untuk satu pesanan saja, dan `--hapus` untuk membersihkannya. `seed_users` aman dijalankan berulang kali, sedangkan `seed_pesanan` menolak berjalan jika sudah ada pesanan, kecuali ditambah opsi `--force`.

### 6. Jalankan server

```bash
python manage.py runserver
```

Buka **http://127.0.0.1:8000/** di browser. Untuk menghentikan server, tekan `Ctrl + C` di terminal.

## Akun uji

Dibuat oleh `python manage.py seed_users`. Login memakai **email** dan password:

| Role  | Email               | Password            | Setelah login masuk ke |
|-------|---------------------|---------------------|------------------------|
| USER  | `nadia@example.com` | `wuwashy-user-123`  | `/dashboard/`          |
| ADMIN | `admin@example.com` | `wuwashy-admin-123` | `/panel/`              |

> Akun ini hanya untuk pengembangan lokal. Jangan dipakai di server produksi.

Untuk mengembalikan password akun uji ke nilai bawaan: `python manage.py seed_users --reset-password`.

## Daftar halaman

| URL | Keterangan | Akses |
|-----|------------|-------|
| `/` | Beranda | Publik |
| `/about/`, `/services/` | Mengarah ke bagian terkait di beranda | Publik |
| `/booking/` | Form pemesanan (lanjut ke WhatsApp admin) | Publik |
| `/signup/` | Daftar akun pelanggan | Publik |
| `/login/` | Masuk (pelanggan dan admin) | Publik |
| `/dashboard/` | Beranda pelanggan | USER |
| `/akun/` | Akun saya (nama, WhatsApp, tanggal lahir) | USER |
| `/alamat/` | Alamat saya (banyak alamat: tambah, ubah, jadikan utama, hapus) | USER |
| `/pesanan/` | Pesanan saya | USER |
| `/cari/?q=` | Hasil pencarian nomor pesanan | USER |
| `/riwayat/` | Riwayat pesanan (selesai/dibatalkan, filter, halaman) | USER |
| `/notifikasi/` | Notifikasi pesanan, poin, dan hadiah (filter, tandai dibaca) | USER |
| `/poin/` | Poin dan hadiah | USER |
| `/panel/` | Dashboard admin | ADMIN |
| `/panel/pesanan/<id>/` | Detail pesanan dan ubah status | ADMIN |
| `/admin/` | Django Admin bawaan (kelola data mentah) | Superuser |

Pengunjung yang belum login lalu membuka halaman USER atau ADMIN akan diarahkan ke `/login/`. Akun USER yang membuka `/panel/` mendapat galat 403.

## Struktur proyek

```
.
├── manage.py
├── requirements.txt
├── config/                  # pengaturan proyek (settings, urls, wsgi/asgi)
└── laundry/                 # aplikasi utama
    ├── models.py            # Booking, Profile, Alamat, PoinLog, Notifikasi
    ├── notifikasi.py        # pembuat notifikasi (kelas abstrak + subkelas per status, poin, hadiah)
    ├── kotak_notifikasi.py  # data halaman Notifikasi (filter, hitungan, pembagian halaman)
    ├── views.py, urls.py    # halaman dan routing
    ├── forms.py             # form booking, login, signup, akun saya, dan tagihan
    ├── poin.py, services.py # logika poin, katalog layanan, dan hadiah
    ├── panel.py             # data ringkasan untuk panel admin
    ├── signals.py           # pemberian poin otomatis saat pesanan selesai; kegagalan notifikasi dicatat di log
    ├── templates/laundry/   # template HTML
    ├── static/laundry/      # CSS dan gambar
    ├── management/commands/ # seed_users, seed_pesanan
    ├── migrations/
    └── tests.py
```

## Penerapan OOP (4 Pilar)

Proyek ini bukan sekadar kumpulan function Django biasa — beberapa bagian logika yang berulang atau bercabang (notifikasi, laporan Excel, autentikasi, model lokasi) sengaja dirancang memakai class, supaya setiap pilar OOP punya alasan konkret, bukan sekadar formalitas tugas kuliah.

### 1. Abstraksi — sembunyikan "bagaimana", tonjolkan "apa"

| Kelas | Lokasi | Kenapa dipakai |
|---|---|---|
| `PembuatNotifikasi(ABC)` | `laundry/notifikasi.py:24` | Pemanggil (`views.py`, `signals.py`) cukup tahu ada method `.buat()` yang menghasilkan notifikasi. Cara menyusun *isi* pesan (`isi()`) wajib diisi tiap jenis notifikasi lewat `@abstractmethod`, jadi tidak mungkin ada subclass yang lupa mengimplementasikannya — Python akan menolaknya saat class itu dibuat instance-nya.
| `Laporan(ABC)` | `laundry/laporan.py:99` | Sama polanya: kerangka umum laporan (periode, judul, nama berkas) ada di satu tempat; tiap jenis laporan (Ringkasan, Pendapatan, Rekap, Mingguan) tinggal mengisi `isi()`.
| `Gaya`, `Sel`, `Lembar`, `BukuKerja` | `laundry/ekspor.py` | Detail teknis pustaka `openpyxl` (styling, merge cell, lebar kolom) dibungkus jadi API sederhana, supaya `laporan.py` fokus ke *isi* laporan, bukan cara menulis file `.xlsx`.
| `PenulisLaporan(ABC)` | `laundry/ekspor.py:186` | Kontrak minimal yang dibutuhkan laporan untuk menulis dirinya ke berkas (`lembar()` dan `simpan()`, keduanya `@abstractmethod`). `BukuKerja` (`.xlsx`) adalah salah satu implementasinya, jadi format lain bisa ditambahkan tanpa mengubah `laporan.py`.

**Alasan:** tanpa abstraksi, setiap tempat yang butuh "buat notifikasi" atau "buat laporan" harus tahu detail lengkap tiap jenisnya — rawan `if/elif` yang membengkak tiap kali ada status atau jenis laporan baru.

### 2. Pewarisan — hindari duplikasi kode antar hal yang mirip

| Relasi | Lokasi | Kenapa dipakai |
|---|---|---|
| `TitikPeta` (abstract model) → `Booking`, `Alamat` | `laundry/models.py:22`, `:48`, `:325` | `Booking` dan `Alamat` sama-sama punya titik koordinat peta dan property `link_peta`. Daripada menulis kolom `latitude`/`longitude` dan logika link Google Maps dua kali, keduanya ditulis sekali di `TitikPeta` (`Meta.abstract = True`, jadi tidak membuat tabel sendiri) lalu diwarisi.
| `PembuatNotifikasi` → `NotifBerbasisTeks` → `NotifDiterima`, `NotifDijemput`, ... | `laundry/notifikasi.py:53-99` | Mayoritas notifikasi cuma beda judul & templat teks — `NotifBerbasisTeks` menyediakan `isi()` generik berbasis `templat.format(...)`, subclass di bawahnya tinggal mengisi 2-3 atribut.
| `Laporan` → `LaporanRingkasan`, `LaporanPendapatan`, `LaporanRekap`, `LaporanMingguan` | `laundry/laporan.py:157-234` | Logika bersama (periode, nama berkas, kepala halaman) tinggal sekali di induk. Hitungan khusus (status, layanan, harian) diwarisi lewat mixin, mis. `LaporanRingkasan(StatistikStatusMixin, StatistikLayananMixin, Laporan)`.
| `FormDasar` → `FormProfil` → `ProfilAkunForm`, `UbahKataSandiForm`, `NotifikasiForm` | `laundry/forms.py:224-487` | Validasi dasar form akun ditulis sekali, lalu diwarisi form yang lebih spesifik.
| `EmailBackend(ModelBackend)` | `laundry/backends.py:5` | Memanfaatkan seluruh mekanisme auth bawaan Django (`user_can_authenticate`, dsb.), cuma mengganti cara mencari user.
| `TagihanTerkunci(Exception)` | `laundry/models.py:14` | Exception sendiri yang mewarisi `Exception` bawaan Python.

**Alasan:** sebagian besar kelas di atas "mirip tapi tidak sama" — pewarisan memastikan bagian yang sama ditulis sekali, dan perubahan di induk otomatis berlaku ke semua turunannya.

### 3. Polimorfisme — satu pemanggilan, hasil berbeda sesuai kelasnya

| Contoh | Lokasi | Kenapa dipakai |
|---|---|---|
| `kirim_notifikasi_status(booking)` | `laundry/notifikasi.py:187-190` | Memanggil `kelas(booking).buat()` tanpa `if/elif` per status pesanan — kelas mana yang dipanggil ditentukan lewat dict `DAFTAR`, dan masing-masing kelas tahu cara menyusun isi pesannya sendiri.
| `NotifSelesai.isi()` & `.tautan()` meng-override induknya | `laundry/notifikasi.py:107-119` | Notifikasi "pesanan selesai" perlu menambahkan info poin dan tautan "Pesan lagi" yang beda dari notifikasi status lain — cukup override dua method, sisanya tetap pakai milik induk (`super().isi()`).
| `buat_laporan(jenis, ...)` | `laundry/laporan.py` | Sama seperti notifikasi: memanggil `.bangun()` tanpa peduli jenis laporannya.
| `EmailBackend.authenticate()` | `laundry/backends.py:11` | Django memanggil `authenticate()` yang sama persis seperti saat memakai `ModelBackend` biasa, tapi implementasinya di sini dicari lewat email, bukan username.

**Alasan:** menambah status notifikasi atau jenis laporan baru cukup menambah satu class + satu baris di dict — kode pemanggil (`views.py`, `signals.py`) tidak perlu disentuh sama sekali, sehingga kecil risiko lupa menambah cabang `if` di suatu tempat.

### 4. Enkapsulasi — sembunyikan detail, ekspos lewat property/method

| Contoh | Lokasi | Kenapa dipakai |
|---|---|---|
| `TitikPeta.link_peta` (property) | `laundry/models.py:34-41` | Cara menyusun URL Google Maps (format desimal 6 digit, cek dulu apakah titiknya ada) dibungkus di satu property — pemanggil cukup akses `booking.link_peta`, tidak perlu tahu formatnya.
| `PembuatNotifikasi._booking`, `NotifSelesai._teks_poin()` | `laundry/notifikasi.py:33`, `:110-113` | Awalan garis bawah (`_`) menandai atribut/method internal yang tidak dimaksudkan diakses dari luar kelas — detail "cara mencari baris poin pesanan ini di `PoinLog`" disembunyikan di satu method kecil.
| `KotakNotifikasi` | `laundry/kotak_notifikasi.py` | Logika filter, hitung jumlah per kategori, dan pembagian halaman untuk halaman Notifikasi dibungkus jadi satu objek, bukan tersebar sebagai variabel lepas di `views.py`.
| `RiwayatPesanan` | `laundry/riwayat.py` | Sama polanya untuk halaman Riwayat pesanan pelanggan.

**Alasan:** halaman (`views.py`) jadi lebih pendek dan mudah dibaca karena detail "bagaimana" query/perhitungan dilakukan tersembunyi di dalam kelasnya masing-masing; kalau logikanya perlu diubah, cukup satu tempat yang disentuh.

### Tambahan: Prinsip SOLID

Selain empat pilar di atas, beberapa bagian dirapikan mengikuti prinsip SOLID. Penanda `OOP - SRP/OCP/ISP/DIP` juga ada di komentar kodenya.

| Prinsip | Lokasi | Kenapa dipakai |
|---|---|---|
| **SRP** — `_proses_tagihan()` dan `_proses_status()` | `laundry/views.py:282`, `:305` | Aturan form tagihan dan aturan perubahan status pesanan punya alasan berubah yang berbeda, jadi masing-masing dipisah ke satu fungsi. `admin_pesanan_detail()` tinggal memilih yang dipanggil.
| **SRP** — `Booking.pesan_whatsapp`, `Booking.url_whatsapp_booking` | `laundry/models.py:192`, `:211` | Format pesan WhatsApp ke admin adalah aturan domain, jadi tempatnya di model, bukan di view. `booking()` cukup `redirect(b.url_whatsapp_booking)`.
| **OCP** — `_AKSI_PESANAN` | `laundry/views.py:337` | Menambah aksi baru di halaman detail pesanan = satu baris di dict + satu fungsi baru, tanpa mengubah `admin_pesanan_detail()`. Tanpa `aksi` yang dikenal, yang dijalankan adalah `_proses_status`.
| **ISP** — `StatistikStatusMixin`, `StatistikLayananMixin`, `StatistikHarianMixin` | `laundry/laporan.py:45`, `:64`, `:79` | Hitungan khusus per jenis laporan dipisah jadi mixin kecil, sehingga tiap laporan hanya mewarisi yang ia pakai. `LaporanRekap` (`:211`) tidak mewarisi satu pun karena memang tidak membutuhkannya.
| **DIP** — `PenulisLaporan` dan `Laporan.bangun(pembuat_buku=BukuKerja)` | `laundry/ekspor.py:186`, `laundry/laporan.py:148` | Pembuat berkas laporan diterima lewat parameter dan bisa diganti pemanggil tanpa mengubah `bangun()`. Bawaannya tetap `BukuKerja` (`.xlsx`).

**Alasan:** view dan kelas laporan jadi lebih kecil dan fokus, dan menambah aksi atau jenis laporan tidak memaksa mengubah kode yang sudah berjalan.

## Penanganan error dan logging

Error yang bisa diperkirakan ditangkap secara spesifik (tidak ada `except:` kosong), lalu diubah menjadi pesan ke pengguna, halaman 404, atau catatan log, bukan error 500.

| Lokasi | Yang ditangani | Perilaku |
|--------|----------------|----------|
| `laundry/views.py:105` | `IntegrityError` | Dua pendaftaran dengan email sama pada saat bersamaan: ditampilkan sebagai galat pada kolom email. |
| `laundry/views.py:291` | `TagihanTerkunci` | Tagihan yang sudah dikunci (poin sudah diberikan) ditolak dengan pesan ke admin. |
| `laundry/views.py:365`, `:463`, `laundry/panel.py:188` | `ValueError`, `TypeError` | Tanggal atau id dari URL/form yang tidak valid menjadi 404 atau nilai kosong. |
| `laundry/poin.py:60` | `IntegrityError` | Dua proses memberi poin bersamaan: constraint database membatalkan yang kedua dan kejadiannya dicatat di log. |
| `laundry/signals.py:42` | `Exception` | Notifikasi hanya pelengkap. Bila gagal, pesanan tetap tersimpan dan error dicatat lewat `logger.exception`. Satu-satunya `except Exception` di proyek ini. |
| `laundry/backends.py:18`, `:22` | `DoesNotExist`, `MultipleObjectsReturned` | Login dengan email yang tidak ada atau ganda ditolak. |
| `config/settings.py:175`, `:197` | `ImproperlyConfigured` | `WHATSAPP_ADMIN` dan `DJANGO_HSTS_SECONDS` harus berupa angka. Bila tidak, aplikasi menolak berjalan dengan pesan yang jelas. |

Validasi input memakai `ValidationError` (`laundry/forms.py`), akses terlarang memakai `PermissionDenied` (`laundry/decorators.py:19`, tampil sebagai 403), dan perintah seed memakai `CommandError`.

Log aplikasi (logger `laundry`) diatur lewat `LOGGING` di `config/settings.py:204` dan tampil di konsol atau log server.

## Konfigurasi yang bisa disesuaikan

Dibaca dari environment variable atau file `.env` (contoh: `.env.example`), dengan nilai bawaan untuk pengembangan lokal. Daftar yang paling penting ada di `config/settings.py`:

| Pengaturan | Fungsi |
|------------|--------|
| `WHATSAPP_ADMIN` | Nomor WhatsApp tujuan booking, format `62812xxxx` tanpa tanda `+`. Harus berisi angka saja, bila tidak aplikasi menolak berjalan |
| `OUTLET_NAMA`, `OUTLET_KOTA` | Identitas outlet di sidebar panel admin |

Daftar layanan dan harga ada di `SERVICES`, sedangkan katalog hadiah di `HADIAH`, keduanya dalam `laundry/services.py`. Penukaran voucher hadiah belum dibuat.

## Menjalankan tes

```bash
python manage.py test
```

> Semua tes lulus (248 tes). Tes fitur akun, pencarian, tagihan, notifikasi (data), dan konfigurasi produksi ada di `laundry/tests_akun.py`; tes halaman Notifikasi di `laundry/tests_notifikasi.py`; tes laporan admin di `laundry/tests_laporan.py`.


## Kolaborasi tim dan mencegah merge conflict

*Merge conflict* terjadi ketika dua orang mengubah baris yang sama (atau berdekatan) di file yang sama, lalu Git tidak tahu versi mana yang dipakai. Mencegahnya jauh lebih mudah daripada memperbaikinya. Mohon seluruh anggota tim mengikuti aturan berikut.

### Aturan dasar

1. **Jangan bekerja langsung di `main`.** Satu tugas = satu branch. Gabungkan ke `main` lewat Pull Request (PR).
2. **Selalu mulai dari `main` yang terbaru.** Sebelum membuat branch baru, ambil dulu pembaruan terakhir.
3. **Sinkronkan sering-sering.** Tarik pembaruan `main` ke branch Anda minimal sekali sehari, jangan menunggu berminggu-minggu.
4. **Buat perubahan kecil dan fokus.** Satu PR sebaiknya hanya mengerjakan satu hal. Perubahan besar yang menyentuh banyak file hampir pasti bentrok.
5. **Bagi pekerjaan per file/fitur.** Sebelum mulai, beri tahu tim file apa yang akan Anda ubah, terutama file rawan bentrok (lihat tabel di bawah).
6. **Jangan memformat ulang file yang bukan bagian tugas Anda.** Mengubah indentasi atau merapikan seluruh file membuat Git menganggap semua barisnya berubah.
7. **Pastikan `.gitignore` dipatuhi.** Jangan pernah meng-commit `db.sqlite3`, `.venv/`, `__pycache__/`, atau file `.env`. Database lokal setiap orang berbeda, dan file biner seperti itu tidak bisa digabung.

### Alur kerja harian

```bash
# 1. Ambil kondisi terbaru
git checkout main
git pull origin main

# 2. Buat branch untuk tugas Anda
git checkout -b fitur/nama-singkat-tugas

# 3. Kerjakan, lalu commit secara berkala
git add <file-yang-diubah>
git commit -m "Pesan commit yang jelas"

# 4. Sebelum push, tarik pembaruan main ke branch Anda
git fetch origin
git merge origin/main        # atau: git rebase origin/main (sepakati satu cara dalam tim)

# 5. Jalankan aplikasi dan tes, pastikan masih berjalan
python manage.py migrate
python manage.py test

# 6. Kirim branch, lalu buat Pull Request di GitHub
git push origin fitur/nama-singkat-tugas
```

Gunakan awalan nama branch yang seragam, misalnya `fitur/...`, `perbaikan/...`, atau `dokumen/...`. Hindari `git add .` secara membabi buta; periksa dulu dengan `git status` agar tidak ikut meng-commit file yang tidak dimaksud.

### File yang rawan bentrok di proyek ini

| File / folder | Alasan rawan | Saran |
|---------------|--------------|-------|
| `laundry/migrations/` | Dua orang yang sama-sama mengubah model akan membuat migrasi bernomor sama (misalnya dua file `0005_...`) | Lihat bagian "Konflik migrasi Django" di bawah |
| `laundry/models.py` | Semua perubahan struktur data berkumpul di sini | Beri tahu tim sebelum mengubah model; selesaikan dan gabungkan secepatnya |
| `laundry/views.py`, `laundry/urls.py` | Setiap halaman baru menambah baris di file yang sama | Tambahkan di bagian yang berbeda; merge lebih sering |
| `laundry/tests.py` | File sangat panjang (sekitar 36 KB) dan semua orang menambah tes di sana | Tambahkan tes baru di akhir kelas/bagian milik fitur Anda, jangan menyisipkan di tengah |
| `config/settings.py` | Pengaturan global yang dipakai bersama | Ubah hanya bila perlu, dan jangan commit pengaturan khusus mesin Anda |
| `laundry/static/laundry/*.css` | File CSS besar (`dashboard.css`, `panel.css`, `style.css`) | Kerjakan bagian halaman yang berbeda, dan jangan merapikan ulang seluruh file |
| `laundry/templates/laundry/*_base.html` | Template induk dipakai banyak halaman | Koordinasikan sebelum mengubah |

### Konflik migrasi Django

Ini sumber konflik paling khas di proyek Django. Jika branch A dan branch B sama-sama menjalankan `makemigrations` dari kondisi yang sama, keduanya menghasilkan migrasi dengan nomor berurutan yang sama. Setelah digabung, Django akan menolak berjalan dengan pesan *"Conflicting migrations detected"*.

Cara mencegah dan menanganinya:

- **Jangan mengedit migrasi yang sudah di-merge ke `main`.** Jika perlu perubahan lagi, buat migrasi baru.
- **Selalu tarik `main` terbaru sebelum menjalankan `makemigrations`**, agar nomor migrasi Anda melanjutkan yang terakhir.
- **Commit file migrasi bersama perubahan `models.py`-nya** dalam PR yang sama.
- **Jangan hapus lalu buat ulang migrasi** hanya untuk menghindari konflik.
- Jika konflik sudah terjadi setelah menarik `main`, jalankan:

  ```bash
  python manage.py makemigrations --merge
  python manage.py migrate
  ```

  Perintah ini membuat satu migrasi penggabung. Commit file tersebut dalam branch Anda.
- Jika database lokal Anda menjadi aneh karena migrasi, cara paling aman adalah mengulang dari awal: hapus `db.sqlite3`, lalu jalankan `migrate` dan `seed_users` lagi (lihat bagian "Masalah umum").

### Jika terjadi konflik

Git akan menandai file bermasalah dengan penanda seperti ini:

```
<<<<<<< HEAD
versi di branch Anda
=======
versi dari main
>>>>>>> origin/main
```

Langkah penanganannya:

1. Jalankan `git status` untuk melihat file yang konflik (ditandai *both modified*).
2. Buka file tersebut, putuskan isi akhir yang benar (bisa gabungan keduanya), lalu **hapus ketiga baris penanda** (`<<<<<<<`, `=======`, `>>>>>>>`).
3. Jika ragu, tanyakan kepada rekan yang mengubah bagian itu. Jangan asal memilih salah satu versi.
4. Jalankan `python manage.py test` dan buka aplikasi untuk memastikan semuanya masih berfungsi.
5. Selesaikan:

   ```bash
   git add <file-yang-sudah-diperbaiki>
   git commit        # untuk merge; jika memakai rebase: git rebase --continue
   ```

6. Ingin membatalkan proses merge dan kembali ke kondisi awal? Jalankan `git merge --abort` (atau `git rebase --abort`).

### Saran pengaturan repositori (untuk pemilik repo)

- Aktifkan **branch protection** untuk `main` di GitHub (*Settings > Branches*): wajib lewat Pull Request dan minimal satu orang me-review.
- Sepakati satu cara menyinkronkan branch (*merge* atau *rebase*) agar riwayat tidak campur aduk.
- Jika tim memakai Windows dan macOS/Linux bersamaan, perbedaan akhir baris (CRLF/LF) bisa membuat seluruh file terlihat berubah. Atur sekali per perangkat: Windows `git config --global core.autocrlf true`, macOS/Linux `git config --global core.autocrlf input`.

## Masalah umum

| Gejala | Solusi |
|--------|--------|
| `python` atau `pip` tidak dikenali | Di macOS/Linux coba `python3` dan `pip3`. Di Windows, pasang ulang Python dan centang *Add Python to PATH*. |
| `No module named django` | Virtual environment belum aktif atau dependensi belum terpasang. Aktifkan `.venv`, lalu jalankan `pip install -r requirements.txt`. |
| `Port is already in use` | Jalankan di port lain: `python manage.py runserver 8001`. |
| Muncul peringatan migrasi belum diterapkan | Jalankan `python manage.py migrate`. |
| Ingin mengulang database dari awal | Hentikan server, hapus file `db.sqlite3`, lalu ulangi langkah 4 dan 5. |
| Tampilan tanpa gambar/CSS | Pastikan server dijalankan dengan `runserver` dari folder yang berisi `manage.py`. |

## Deploy ke server

Tanpa file `.env`, aplikasi berjalan dalam mode pengembangan (`DEBUG` aktif). Untuk server:

1. Pasang dependensi dan salin pengaturan:

   ```bash
   pip install -r requirements.txt
   cp .env.example .env        # lalu isi DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, dan DJANGO_CSRF_TRUSTED_ORIGINS
   ```

2. Siapkan database dan file static:

   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   ```

3. Jalankan dengan gunicorn (file `Procfile` sudah tersedia untuk platform ala-Heroku, mis. Render):

    ```bash
    gunicorn config.wsgi
    ```

 Catatan Program:

- Dengan `DJANGO_DEBUG=False`, aplikasi menolak berjalan bila `DJANGO_SECRET_KEY` kosong, dan cookie otomatis dibuat aman (HTTPS).
- `DJANGO_HSTS_SECONDS` (opsional, hanya berlaku saat `DJANGO_DEBUG=False`) harus berupa angka dalam detik. Nilai lain membuat aplikasi menolak berjalan dengan pesan yang jelas.
- File static dilayani oleh WhiteNoise, tanpa perlu Nginx.
- Versi Python dikunci lewat `.python-version` (3.12); sebagian besar platform modern membacanya otomatis saat build.
- SQLite cukup untuk uji coba. Untuk produksi isi `DATABASE_URL` (mis. PostgreSQL) — driver `psycopg2-binary` sudah termasuk di `requirements.txt`.
- Pengiriman email (`MAILERS` di `config/settings.py`) masih pakai console backend (belum ada fitur yang benar-benar mengirim email, mis. reset password). Kalau fitur itu dibangun nanti, ganti ke backend SMTP dan hapus `'mail.E001'` dari `SILENCED_SYSTEM_CHECKS`.
- Jangan pakai akun dari `seed_users` di server produksi.