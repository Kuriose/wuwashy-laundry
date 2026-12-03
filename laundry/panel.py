"""Data ringkasan untuk dashboard admin (view tetap tipis, logika hitung di sini).

OOP - Enkapsulasi: dua halaman terberat di panel admin (Ringkasan dan Daftar Pesanan) dulunya
berupa fungsi tunggal yang menerima parameter (sekarang / params, url_name, sekarang) lalu
mengopernya ke banyak langkah internal. RingkasanDashboard dan DaftarPesananAdmin membungkus
parameter itu jadi atribut instance sekali di __init__; pemanggil (view) hanya perlu tahu satu
method publik per kelas (ringkasan() dan konteks()), sama seperti pola RiwayatPesanan/KotakNotifikasi.
"""
from datetime import date, datetime, time, timedelta
from urllib.parse import urlencode
import calendar

from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.urls import reverse
from django.utils import formats, timezone

from .models import Booking
from .services import normalisasi_wa, rupiah

# (kunci, label, status Booking yang masuk kelompok, warna di donut)
KELOMPOK = (
    ('menunggu', 'Menunggu', ('menunggu',), '#0b1230'),
    ('diproses', 'Diproses', ('dijemput', 'diproses'), '#1e96fc'),
    ('siap', 'Siap Diambil', ('siap', 'diantar'), '#2fc4a8'),
    ('selesai', 'Selesai', ('selesai',), '#ccff48'),
    ('dibatalkan', 'Dibatalkan', ('dibatalkan',), '#9aa4bd'),
)
_KELOMPOK_DARI_STATUS = {s: (key, label) for key, label, statuses, _ in KELOMPOK for s in statuses}
_LANGKAH_SKALA = (1, 2, 5, 10, 20, 25, 40, 50, 100, 200, 250, 400, 500, 1000, 2000, 5000)


def kelompok_status(status):
    """Status Booking -> (kunci, label) kelompok dashboard."""
    return _KELOMPOK_DARI_STATUS.get(status, ('menunggu', 'Menunggu'))


def _hitung_kelompok(qs):
    mentah = {r['status']: r['n'] for r in qs.order_by().values('status').annotate(n=Count('id'))}
    return {key: sum(mentah.get(s, 0) for s in statuses) for key, _, statuses, _ in KELOMPOK}


def skala_sumbu(maks):
    """Tinggi sumbu Y yang 'rapi': 4 interval, mis. maks 160 -> [160, 120, 80, 40, 0]."""
    langkah = next((s for s in _LANGKAH_SKALA if s * 4 >= maks), None)
    if langkah is None:
        langkah = -(-maks // 4)  # pembulatan ke atas
    return [langkah * i for i in range(4, -1, -1)]


def _desimal(angka, digit=1):
    return f'{angka:.{digit}f}'.replace('.', ',')


def _gradien_donut(jumlah, total):
    if not total:
        return 'conic-gradient(#e3e8f3 0 100%)'
    potongan, awal = [], 0.0
    for key, _, _, warna in KELOMPOK:
        n = jumlah[key]
        if not n:
            continue
        akhir = awal + n * 100 / total
        potongan.append(f'{warna} {awal:.2f}% {akhir:.2f}%')
        awal = akhir
    return f"conic-gradient({', '.join(potongan)})"


def hitung_sidebar():
    """Angka di sidebar admin (seluruh waktu), dipakai semua halaman panel."""
    jumlah = _hitung_kelompok(Booking.objects.all())
    return {'semua': rupiah(sum(jumlah.values())), **{k: rupiah(v) for k, v in jumlah.items()}}


class RingkasanDashboard:
    """Data untuk halaman utama Panel Admin: kartu statistik, grafik volume harian, donut status,
    dan daftar pesanan terbaru.

    OOP - Enkapsulasi: `sekarang` dan seluruh query turunannya (awal hari, awal bulan, queryset
    bulan berjalan) sebelumnya menjadi parameter yang dioper ke banyak baris kode di satu fungsi
    panjang. Di sini semuanya tersimpan sekali sebagai atribut instance (_sekarang, _semua, _bulan).
    OOP - Abstraksi: pemanggil (admin_dashboard) tidak perlu paham proses hitung gradien donut atau
    skala sumbu grafik; cukup panggil method publik ringkasan() dan pakai dict yang dikembalikan.
    """

    def __init__(self, sekarang=None):
        self._sekarang = timezone.localtime(sekarang or timezone.now())
        self._awal_hari = self._sekarang.replace(hour=0, minute=0, second=0, microsecond=0)
        self._awal_bulan = self._awal_hari.replace(day=1)
        self._semua = Booking.objects.all()
        self._bulan = self._semua.filter(dibuat__gte=self._awal_bulan)

    def ringkasan(self):
        """Dict siap pakai sebagai context template halaman admin_dashboard."""
        # --- kartu statistik, grafik, donut: periode bulan berjalan ---
        jml = _hitung_kelompok(self._bulan)
        total = sum(jml.values())
        aktif = jml['menunggu'] + jml['diproses'] + jml['siap']
        tingkat = jml['selesai'] * 100 / total if total else 0

        batang, sumbu = self._batang_dan_sumbu()
        semua_jml = _hitung_kelompok(self._semua)  # sidebar: seluruh waktu
        terbaru = self._terbaru()

        return {
            'sekarang': self._sekarang,
            'awal_bulan': self._awal_bulan,
            'stat': {
                'total': rupiah(total),
                'masuk_hari_ini': rupiah(self._bulan.filter(dibuat__gte=self._awal_hari).count()),
                'aktif': rupiah(aktif),
                'selesai': rupiah(jml['selesai']),
                'selesai_hari_ini': rupiah(self._semua.filter(status='selesai', diperbarui__gte=self._awal_hari).count()),
                'tingkat': _desimal(tingkat),
            },
            'jml': {k: rupiah(v) for k, v in jml.items()},
            'jumlah_siap': jml['siap'],
            'donut': {
                'gradien': _gradien_donut(jml, total),
                'legenda': [
                    {'label': label, 'jumlah': rupiah(jml[key]), 'warna': warna}
                    for key, label, _, warna in KELOMPOK
                ],
            },
            'batang': batang,
            'sumbu': sumbu,
            'sidebar': {'semua': rupiah(sum(semua_jml.values())), **{k: rupiah(v) for k, v in semua_jml.items()}},
            'terbaru': terbaru,
            'jumlah_terbaru': len(terbaru),
            'jumlah_semua': rupiah(sum(semua_jml.values())),
        }

    # ---------- bagian-bagian ringkasan() ----------
    def _batang_dan_sumbu(self):
        """Grafik volume harian (tanggal 1 s.d. hari ini) + skala sumbu Y-nya."""
        per_hari = {
            r['hari']: r['n']
            for r in self._bulan.annotate(hari=TruncDate('dibuat')).order_by().values('hari').annotate(n=Count('id'))
        }
        tanggal = [date(self._sekarang.year, self._sekarang.month, d) for d in range(1, self._sekarang.day + 1)]
        nilai = [per_hari.get(t, 0) for t in tanggal]
        sumbu = skala_sumbu(max(nilai))
        puncak = sumbu[0] or 1
        batang = [
            {'tanggal': t, 'jumlah': n, 'persen': round(n * 100 / puncak)}
            for t, n in zip(tanggal, nilai)
        ]
        return batang, sumbu

    def _terbaru(self):
        """Lima pesanan terbaru (seluruh waktu), untuk kartu "Pesanan terbaru"."""
        return [
            {
                'pk': b.pk, 'resi': b.resi, 'nama': b.nama, 'whatsapp': b.whatsapp,
                'tanggal': timezone.localtime(b.dibuat), 'layanan': b.nama_layanan,
                'total': rupiah(b.total), 'penyerahan': b.penyerahan,
                'status_key': kelompok_status(b.status)[0], 'status_label': kelompok_status(b.status)[1],
            }
            for b in self._semua.order_by('-dibuat', '-id')[:5]
        ]


# ─────────────────────────────────────── DAFTAR PESANAN ───────────────────────
PER_HALAMAN = 8

# Kelompok status untuk halaman filter (None = semua)
STATUS_HALAMAN = {
    'admin_pesanan':   None,
    'admin_menunggu':  ('menunggu',),
    'admin_diproses':  ('dijemput', 'diproses'),
    'admin_selesai':   ('selesai',),
    'admin_dibatalkan':('dibatalkan',),
}


def _baris(b):
    kunci, label = kelompok_status(b.status)
    return {
        'pk': b.pk, 'resi': b.resi, 'nama': b.nama, 'whatsapp': b.whatsapp,
        'tanggal': timezone.localtime(b.dibuat), 'layanan': b.nama_layanan,
        'total': rupiah(b.total), 'penyerahan': b.penyerahan,
        'status_key': kunci, 'status_label': label,
    }


def _tanggal(teks):
    try:
        return date.fromisoformat((teks or '').strip())
    except ValueError:
        return None


def label_periode(dari, sampai):
    if not dari or not sampai:
        return 'Semua waktu'
    if dari == sampai:
        return formats.date_format(dari, 'j F Y')
    if (dari.year, dari.month) == (sampai.year, sampai.month):
        return f'{dari.day}–{formats.date_format(sampai, "j F Y")}'
    if dari.year == sampai.year:
        return f'{formats.date_format(dari, "j F")} – {formats.date_format(sampai, "j F Y")}'
    return f'{formats.date_format(dari, "j F Y")} – {formats.date_format(sampai, "j F Y")}'


def _kandidat_wa(q):
    digit = ''.join(c for c in q if c.isdigit())
    if len(digit) < 3:
        return set()
    kandidat = {digit}
    if digit.startswith('0'):   kandidat.add('62' + digit[1:])
    elif digit.startswith('62'): kandidat.add('0' + digit[2:])
    elif digit.startswith('8'): kandidat.update({'0'+digit, '62'+digit})
    norm = normalisasi_wa(q)
    if norm: kandidat.update({norm, '0'+norm[2:]})
    return kandidat


def _qs(**kw):
    return urlencode({k: v for k, v in kw.items() if v})


class DaftarPesananAdmin:
    """Data untuk halaman daftar pesanan admin (Semua/Menunggu/Diproses/Selesai/Dibatalkan):
    pencarian, filter periode, dan pembagian halaman.

    OOP - Enkapsulasi: `params` (dari request.GET), `url_name` (penentu filter status), dan
    `sekarang` sebelumnya dioper sebagai tiga parameter terpisah yang harus "dibawa" ke setiap
    langkah (baca filter, susun query, bangun tautan halaman). Di sini ketiganya dibaca dan
    divalidasi sekali saja di __init__ menjadi atribut instance; pemanggil (view) hanya perlu
    tahu satu method publik: konteks().

    url_name menentukan filter status lewat STATUS_HALAMAN: None = semua, ('menunggu',) = hanya
    menunggu, dst. Bawaan periode: bulan berjalan. Tanggal rusak (tidak valid) diabaikan.
    """
    PER_HALAMAN = 8

    def __init__(self, params, url_name='admin_pesanan', sekarang=None):
        self._sekarang = timezone.localtime(sekarang or timezone.now())
        self._hari_ini = self._sekarang.date()
        self._bulan_ini = self._hari_ini.replace(day=1)
        self._zona = timezone.get_current_timezone()
        self._filter_status = STATUS_HALAMAN.get(url_name)

        self._hal = params.get('hal')
        self._q = (params.get('q') or '').strip()[:100]
        self._semua_waktu = params.get('periode') == 'semua'
        dari_in = _tanggal(params.get('dari'))
        sampai_in = _tanggal(params.get('sampai'))
        if self._semua_waktu:
            self._dari = self._sampai = None
        else:
            self._dari, self._sampai = dari_in or self._bulan_ini, sampai_in or self._hari_ini
            if self._dari > self._sampai:
                self._dari, self._sampai = self._sampai, self._dari
        self._periode_kustom = self._semua_waktu or bool(dari_in or sampai_in)

    # ---------- query ----------
    def _terfilter(self):
        qs = Booking.objects.all()
        if self._filter_status:
            qs = qs.filter(status__in=self._filter_status)
        if self._dari:
            qs = qs.filter(dibuat__gte=timezone.make_aware(datetime.combine(self._dari, time.min), self._zona))
        if self._sampai:
            qs = qs.filter(dibuat__lt=timezone.make_aware(
                datetime.combine(self._sampai + timedelta(days=1), time.min), self._zona))
        if self._q:
            cocok = Q(resi__icontains=self._q) | Q(nama__icontains=self._q)
            for nomor in _kandidat_wa(self._q):
                cocok |= Q(whatsapp__contains=nomor)
            qs = qs.filter(cocok)
        return qs.order_by('-dibuat', '-id')

    # ---------- tautan halaman (mempertahankan filter q + periode) ----------
    @property
    def _dasar(self):
        dasar = {'q': self._q}
        if self._semua_waktu:
            dasar['periode'] = 'semua'
        elif self._periode_kustom:
            dasar.update(dari=self._dari.isoformat(), sampai=self._sampai.isoformat())
        return dasar

    def _nomor_halaman(self, halaman):
        dasar = self._dasar
        nomor = []
        for n in halaman.paginator.get_elided_page_range(halaman.number, on_each_side=2, on_ends=1):
            if n == Paginator.ELLIPSIS:
                nomor.append({'titik': True})
            else:
                nomor.append({'n': n, 'url': '?' + _qs(**dasar, hal=n if n > 1 else ''), 'aktif': n == halaman.number})
        return nomor

    # ---------- konteks siap pakai untuk template ----------
    def konteks(self):
        """Dict siap pakai sebagai context template halaman daftar pesanan."""
        halaman = Paginator(self._terfilter(), self.PER_HALAMAN).get_page(self._hal)
        paginator = halaman.paginator
        dasar = self._dasar

        return {
            'q': self._q, 'dari': self._dari, 'sampai': self._sampai, 'semua_waktu': self._semua_waktu,
            'label_periode': label_periode(self._dari, self._sampai),
            'filter_aktif': bool(self._q) or self._periode_kustom,
            'periode_hidden': [(k, v) for k, v in dasar.items() if k != 'q'],
            'qs_bulan_ini': _qs(q=self._q),
            'qs_semua_waktu': _qs(q=self._q, periode='semua'),
            'baris': [_baris(b) for b in halaman.object_list],
            'halaman': halaman,
            'jumlah': rupiah(paginator.count),
            'mulai': halaman.start_index() if paginator.count else 0,
            'akhir': halaman.end_index() if paginator.count else 0,
            'nomor': self._nomor_halaman(halaman),
            'url_sebelumnya': '?' + _qs(**dasar, hal=halaman.number - 1 if halaman.number > 2 else '') if halaman.has_previous() else '',
            'url_berikutnya': '?' + _qs(**dasar, hal=halaman.number + 1) if halaman.has_next() else '',
            'sekarang': self._sekarang,
            'masuk_hari_ini': rupiah(Booking.objects.filter(
                dibuat__gte=timezone.make_aware(datetime.combine(self._hari_ini, time.min), self._zona)).count()),
        }


# ─────────────────────────────────────── LAPORAN TERSIMPAN ───────────────────

NAMA_BULAN_ID = {
    1: 'Januari', 2: 'Februari', 3: 'Maret', 4: 'April',
    5: 'Mei', 6: 'Juni', 7: 'Juli', 8: 'Agustus',
    9: 'September', 10: 'Oktober', 11: 'November', 12: 'Desember',
}
NAMA_BULAN_SINGKAT = {
    1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr',
    5: 'Mei', 6: 'Jun', 7: 'Jul', 8: 'Agt',
    9: 'Sep', 10: 'Okt', 11: 'Nov', 12: 'Des',
}


def _fmt_tanggal(dt):
    """datetime → '11 Okt 2026 · 14.00'"""
    return f"{dt.day} {NAMA_BULAN_SINGKAT[dt.month]} {dt.year} · {dt.hour:02d}.{dt.minute:02d}"


def _fmt_periode_bulan(tahun, bulan, hari_akhir=None):
    """Kembalikan string '1–31 Agustus 2026' (atau sampai hari_akhir bila bulan berjalan)."""
    hari_maks = hari_akhir or calendar.monthrange(tahun, bulan)[1]
    return f"1–{hari_maks} {NAMA_BULAN_ID[bulan]} {tahun}"


def _fmt_periode_minggu(dari, sampai):
    """date, date → '28 Sep – 4 Okt 2026'"""
    if dari.month == sampai.month:
        return f"{dari.day}–{sampai.day} {NAMA_BULAN_SINGKAT[sampai.month]} {sampai.year}"
    return (
        f"{dari.day} {NAMA_BULAN_SINGKAT[dari.month]} – "
        f"{sampai.day} {NAMA_BULAN_SINGKAT[sampai.month]} {sampai.year}"
    )


def _tautan_unduh(jenis, dari, sampai):
    """URL unduh Excel untuk satu laporan (jenis + rentang tanggal)."""
    return f"{reverse('admin_laporan_unduh')}?{urlencode({'jenis': jenis, 'dari': dari.isoformat(), 'sampai': sampai.isoformat()})}"


def laporan_tersimpan(sekarang=None):
    """Data untuk halaman Laporan Tersimpan.

    Mengembalikan:
      - stat: dict dengan jumlah laporan, periode_terbaru, total_pesanan_periode
      - daftar: list laporan (urut terbaru → terlama)
    """
    sekarang = timezone.localtime(sekarang or timezone.now())
    hari_ini = sekarang.date()
    zona = timezone.get_current_timezone()

    semua = Booking.objects.all()
    total_semua = semua.count()

    # ── Bangun daftar laporan berdasarkan data yang tersedia ──────────────────
    # Cari bulan-bulan yang punya data pesanan
    bulan_ada = (
        semua
        .order_by()
        .values_list('dibuat__year', 'dibuat__month')
        .distinct()
        .order_by('-dibuat__year', '-dibuat__month')
    )
    bulan_unik = list(dict.fromkeys((y, m) for y, m in bulan_ada))[:12]

    daftar = []
    for tahun, bulan in bulan_unik:
        bulan_awal = timezone.make_aware(datetime(tahun, bulan, 1, 0, 0, 0), zona)
        if bulan == 12:
            bulan_akhir = timezone.make_aware(datetime(tahun + 1, 1, 1, 0, 0, 0), zona)
        else:
            bulan_akhir = timezone.make_aware(datetime(tahun, bulan + 1, 1, 0, 0, 0), zona)

        n = semua.filter(dibuat__gte=bulan_awal, dibuat__lt=bulan_akhir).count()
        if not n:
            continue

        # Apakah ini bulan berjalan?
        is_berjalan = (tahun == hari_ini.year and bulan == hari_ini.month)

        if is_berjalan:
            hari_akhir = hari_ini.day
            # Laporan "Ringkasan operasional" bulan berjalan dibuat "hari ini pukul sekarang"
            dibuat_ringkasan = sekarang
        else:
            hari_akhir = calendar.monthrange(tahun, bulan)[1]
            # Laporan bulan lalu dibuat tanggal 1 bulan berikutnya pukul 08.00
            if bulan == 12:
                tgl_buat = datetime(tahun + 1, 1, 1, 8, 0)
            else:
                tgl_buat = datetime(tahun, bulan + 1, 1, 8, 0)
            dibuat_ringkasan = timezone.make_aware(tgl_buat, zona)

        nama_bln = NAMA_BULAN_ID[bulan]
        periode_str = _fmt_periode_bulan(tahun, bulan, hari_akhir if is_berjalan else None)

        # Laporan Ringkasan Operasional
        daftar.append({
            'nama': f'Ringkasan operasional {nama_bln}',
            'sub': f'{rupiah(n)} pesanan · Excel (.xlsx)',
            'periode': periode_str,
            'dibuat': _fmt_tanggal(timezone.localtime(dibuat_ringkasan)),
            'dibuat_sort': dibuat_ringkasan,
            'unduh': _tautan_unduh('ringkasan', date(tahun, bulan, 1), date(tahun, bulan, hari_akhir)),
        })

        # Laporan Pendapatan (hanya bulan selesai)
        if not is_berjalan:
            # total pendapatan = sum berat × harga
            pesanan_bln = semua.filter(dibuat__gte=bulan_awal, dibuat__lt=bulan_akhir)
            # Sama dengan isi file Excel: pendapatan = tagihan pesanan yang sudah selesai.
            total_rp = sum(b.total for b in pesanan_bln.filter(status='selesai'))
            dibuat_pendapatan = timezone.make_aware(
                datetime(tahun, bulan + 1 if bulan < 12 else 1,
                         1, 8, 0) if bulan < 12
                else datetime(tahun + 1, 1, 1, 8, 0), zona
            )
            daftar.append({
                'nama': f'Pendapatan {nama_bln}',
                'sub': f'Rp {rupiah(total_rp)} · Excel (.xlsx)',
                'periode': periode_str,
                'dibuat': _fmt_tanggal(timezone.localtime(dibuat_pendapatan)),
                'dibuat_sort': dibuat_pendapatan,
                'unduh': _tautan_unduh('pendapatan', date(tahun, bulan, 1), date(tahun, bulan, hari_akhir)),
            })

        # Laporan Rekap Pesanan (hanya bulan selesai)
        if not is_berjalan:
            dibuat_rekap = timezone.make_aware(
                datetime(tahun, bulan + 1 if bulan < 12 else 1, 1, 8, 0) if bulan < 12
                else datetime(tahun + 1, 1, 1, 8, 0), zona
            )
            daftar.append({
                'nama': f'Rekap pesanan {nama_bln}',
                'sub': f'{rupiah(n)} pesanan · Excel (.xlsx)',
                'periode': periode_str,
                'dibuat': _fmt_tanggal(timezone.localtime(dibuat_rekap)),
                'dibuat_sort': dibuat_rekap,
            'unduh': _tautan_unduh('rekap', date(tahun, bulan, 1), date(tahun, bulan, hari_akhir)),
            })

    # Laporan mingguan: minggu-minggu 4 bulan ke belakang
    minggu_sudah = set()
    for delta_hari in range(7, 5 * 7 + 1, 7):
        senin = hari_ini - timedelta(days=hari_ini.weekday()) - timedelta(weeks=delta_hari // 7 - 1)
        minggu_ke = senin.isocalendar()[1]
        if minggu_ke in minggu_sudah:
            continue
        minggu_sudah.add(minggu_ke)
        minggu_akhir = senin + timedelta(days=6)
        if minggu_akhir > hari_ini:
            minggu_akhir = hari_ini

        awal_mg = timezone.make_aware(datetime.combine(senin, time.min), zona)
        akhir_mg = timezone.make_aware(
            datetime.combine(minggu_akhir + timedelta(days=1), time.min), zona
        )
        n_mg = semua.filter(dibuat__gte=awal_mg, dibuat__lt=akhir_mg).count()
        if not n_mg:
            continue

        # Tanggal pembuatan laporan: hari Senin pekan berikutnya pukul 08.00
        buat_senin = senin + timedelta(weeks=1)
        dibuat_mg = timezone.make_aware(
            datetime(buat_senin.year, buat_senin.month, buat_senin.day, 8, 0), zona
        )
        daftar.append({
            'nama': f'Kinerja layanan mingguan',
            'sub': f'{rupiah(n_mg)} pesanan · Excel (.xlsx)',
            'periode': _fmt_periode_minggu(senin, minggu_akhir),
            'dibuat': _fmt_tanggal(timezone.localtime(dibuat_mg)),
            'dibuat_sort': dibuat_mg,
            'unduh': _tautan_unduh('mingguan', senin, minggu_akhir),
        })

    # Urutkan: terbaru di atas
    daftar.sort(key=lambda x: x['dibuat_sort'], reverse=True)
    # Buang key internal
    for d in daftar:
        del d['dibuat_sort']

    # ── Stat cards ────────────────────────────────────────────────────────────
    # Bulan terbaru yang ada data
    if bulan_unik:
        thn_terbaru, bln_terbaru = bulan_unik[0]
        is_berjalan_terbaru = (
            thn_terbaru == hari_ini.year and bln_terbaru == hari_ini.month
        )
        hari_akhir_terbaru = hari_ini.day if is_berjalan_terbaru else calendar.monthrange(thn_terbaru, bln_terbaru)[1]

        periode_terbaru = _fmt_periode_bulan(
            thn_terbaru, bln_terbaru,
            hari_akhir_terbaru if is_berjalan_terbaru else None,
        )
        bulan_label_terbaru = NAMA_BULAN_ID[bln_terbaru]

        bulan_awal_t = timezone.make_aware(datetime(thn_terbaru, bln_terbaru, 1, 0, 0, 0), zona)
        if bln_terbaru == 12:
            bulan_akhir_t = timezone.make_aware(datetime(thn_terbaru + 1, 1, 1, 0, 0, 0), zona)
        else:
            bulan_akhir_t = timezone.make_aware(datetime(thn_terbaru, bln_terbaru + 1, 1, 0, 0, 0), zona)

        total_periode = semua.filter(dibuat__gte=bulan_awal_t, dibuat__lt=bulan_akhir_t).count()

        if is_berjalan_terbaru:
            dibuat_label = f'Dibuat hari ini pukul {sekarang.hour:02d}.{sekarang.minute:02d}'
        else:
            dibuat_label = f'Dibuat 1 {NAMA_BULAN_ID[bln_terbaru + 1 if bln_terbaru < 12 else 1]} {thn_terbaru if bln_terbaru < 12 else thn_terbaru + 1} pukul 08.00'
    else:
        thn_terbaru, bln_terbaru = hari_ini.year, hari_ini.month
        periode_terbaru = '-'
        bulan_label_terbaru = '-'
        total_periode = 0
        dibuat_label = '-'

    return {
        'sekarang': sekarang,
        'stat': {
            'jumlah_laporan': len(daftar),
            'periode_terbaru': periode_terbaru,
            'bulan_label': bulan_label_terbaru,
            'total_periode': rupiah(total_periode),
            'dibuat_label': dibuat_label,
        },
        'daftar': daftar,
        'ada_laporan': bool(daftar),
        'footer_jumlah': rupiah(len(daftar)),
    }