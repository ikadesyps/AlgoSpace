from django.urls import path
from accounts.views.home import home
from accounts.views.role_views import role_redirect
from accounts.views.dashboard import (
    guru_dashboard, siswa_dashboard,
    guru_materi, siswa_materi,
    guru_tugas, siswa_tugas, guru_tambah_tugas, siswa_submit_tugas, guru_edit_tugas, guru_hapus_tugas, guru_lihat_pengumpulan,
    guru_tambah_materi, guru_edit_materi, guru_hapus_materi,
    guru_quiz, guru_tambah_quiz, guru_edit_quiz, guru_hapus_quiz, guru_hasil_quiz,
    siswa_quiz, siswa_kerjakan_quiz,
    siswa_nilai, guru_beri_nilai, 
    guru_kelola_kelompok, bagi_kelompok_otomatis, 
    daftar_proyek_pjbl, forum_diskusi, uji_algoritma, kirim_chat,
    guru_monitoring_pjbl, pantau_diskusi, guru_kelola_pjbl_global,
    monitoring_redirect, guru_monitoring_detail, tahap_siswa, hapus_semua_kelompok, daftar_siswa_guru, detail_kelas, tambah_kelompok_manual,
    rekap_nilai, 
    # 🌟 KITA TAMBAHKAN IMPORT FUNGSI MANUAL DI SINI:
    guru_input_nilai_massal,
)

urlpatterns = [
    # General
    path('', home, name='home'),
    path('redirect/', role_redirect, name='role_redirect'),

    # Dashboards
    path('guru/', guru_dashboard, name='guru_dashboard'),
    path('siswa/', siswa_dashboard, name='siswa_dashboard'),

    # Materi (Guru & Siswa)
    path('guru/materi/', guru_materi, name='guru_materi'),
    path('guru/materi/tambah/', guru_tambah_materi, name='guru_tambah_materi'),
    path('guru/materi/edit/<int:pk>/', guru_edit_materi, name='guru_edit_materi'),
    path('guru/materi/hapus/<int:pk>/', guru_hapus_materi, name='guru_hapus_materi'),
    path('siswa/materi/', siswa_materi, name='siswa_materi'),

    # Tugas Mandiri (Individu)
    path('guru/tugas/', guru_tugas, name='guru_tugas'),
    path('guru/tugas/tambah/', guru_tambah_tugas, name='guru_tambah_tugas'),
    path('guru/tugas/edit/<int:pk>/', guru_edit_tugas, name='guru_edit_tugas'),
    path('guru/tugas/hapus/<int:pk>/', guru_hapus_tugas, name='guru_hapus_tugas'),
    path('guru/tugas/pengumpulan/<int:pk>/', guru_lihat_pengumpulan, name='guru_lihat_pengumpulan'),
    path('guru/tugas/nilai/<int:pk>/', guru_beri_nilai, name='guru_beri_nilai'),
    path('siswa/tugas/', siswa_tugas, name='siswa_tugas'),
    path('siswa/tugas/submit/<int:tugas_id>/', siswa_submit_tugas, name='siswa_submit_tugas'),

    # Quiz
    path('guru/quiz/', guru_quiz, name='guru_quiz'),
    path('guru/quiz/tambah/', guru_tambah_quiz, name='guru_tambah_quiz'),
    path('guru/quiz/edit/<int:pk>/', guru_edit_quiz, name='guru_edit_quiz'),
    path('guru/quiz/hapus/<int:pk>/', guru_hapus_quiz, name='guru_hapus_quiz'),
    path('guru/quiz/hasil/<int:pk>/', guru_hasil_quiz, name='guru_hasil_quiz'),
    path('siswa/quiz/', siswa_quiz, name='siswa_quiz'),
    path('siswa/quiz/kerjakan/<int:quiz_id>/', siswa_kerjakan_quiz, name='siswa_kerjakan_quiz'),

    # Nilai Gabungan Siswa
    path('nilai/', siswa_nilai, name='siswa_nilai'),

    # Evaluasi & Hasil (Otomatis)
    path('guru/rekap-nilai-pjbl/', rekap_nilai, name='rekap_nilai_pjbl'),
    path('guru/rekap-nilai/', rekap_nilai, name='rekap_nilai'),

    # 🌟 JALUR BARU: Input Nilai Kertas / Manual
    path('guru/input-nilai-massal/', guru_input_nilai_massal, name='guru_input_nilai_massal'),

    # === BAGIAN PROYEK PjBL ===
    path('chat/kirim/', kirim_chat, name='kirim_chat'),
    
    # Sisi Siswa
    path('siswa/proyek-pjbl/', daftar_proyek_pjbl, name='daftar_proyek_pjbl'),
    path('siswa/diskusi/<int:kelompok_id>/', forum_diskusi, name='forum_diskusi'),
    path('uji-algoritma/<int:kelompok_id>/', uji_algoritma, name='uji_algoritma'),
    path('siswa/proyek/tahap/<int:tahap_id>/', tahap_siswa, name='tahap_siswa'),
    
    # Sisi Guru
    path('guru/kelola-kelompok/', guru_kelola_kelompok, name='guru_kelola_kelompok'),
    path('guru/bagi-kelompok-otomatis/', bagi_kelompok_otomatis, name='bagi_kelompok_otomatis'),
    path('guru/proyek/', guru_monitoring_pjbl, name='guru_monitoring_pjbl'),
    path('guru/pantau-diskusi/<int:kelompok_id>/', pantau_diskusi, name='pantau_diskusi'),
    path('guru/proyek/atur-soal-umum/<int:tugas_id>/', guru_kelola_pjbl_global, name='guru_kelola_pjbl_global'),
    path('guru/kelola-kelompok/hapus-semua/', hapus_semua_kelompok, name='hapus_semua_kelompok'),
    path('guru/monitoring/tahap/<int:tahap_id>/', monitoring_redirect, name='monitoring_redirect'),
    path('monitoring/<int:kelompok_id>/', guru_monitoring_detail, name='guru_monitoring_detail'),
    path('guru/daftar-siswa/', daftar_siswa_guru, name='daftar_siswa_guru'),
    path('guru/kelas/<int:kelas_id>/', detail_kelas, name='detail_kelas'),
    path('guru/tambah-kelompok-manual/', tambah_kelompok_manual, name='tambah_kelompok_manual'),
]