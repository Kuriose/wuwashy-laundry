from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.urls import reverse

from .models import Profile


def admin_required(view):
    """Hanya role ADMIN. Anonim -> halaman login admin; USER biasa -> 403."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse('login'))
        if not Profile.untuk(request.user).is_admin:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper


def user_required(view):
    """Hanya role USER (pelanggan). Anonim -> halaman login; ADMIN -> panel admin.

    OOP - Enkapsulasi: aturan "kalau role ADMIN, lempar ke panel admin" sebelumnya ditulis
    ulang sebagai blok kode yang sama persis di 9 view (dashboard, pesanan_saya, poin_hadiah,
    akun_saya, cari_pesanan, alamat_saya, riwayat_pesanan, pengaturan, notifikasi). Di sini
    aturan itu disembunyikan di satu tempat; view pemanggil cukup pakai @user_required tanpa
    perlu tahu *bagaimana* pengecekannya dilakukan -- persis simetris dengan admin_required
    di atas, yang menyembunyikan aturan sebaliknya untuk halaman admin.
    """

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse('login'))
        if Profile.untuk(request.user).is_admin:
            return redirect('admin_dashboard')
        return view(request, *args, **kwargs)

    return wrapper