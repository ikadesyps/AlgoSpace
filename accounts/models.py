from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.utils import timezone
from .managers import UserManager
from django.conf import settings

class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('guru', 'Guru'),
        ('siswa', 'Siswa'),
    )

    username = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True, null=True)

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.username


class Kelas(models.Model):
    nama_kelas = models.CharField(max_length=50)
    jurusan = models.CharField(max_length=100)
    tingkat = models.IntegerField()

    def __str__(self):
        return f"{self.nama_kelas} - {self.jurusan}"


class Guru(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'guru'}
    )
    nip = models.CharField(max_length=30, unique=True)
    mapel = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} (Guru)"


class Siswa(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'siswa'}
    )
    nis = models.CharField(max_length=30, unique=True)
    kelas = models.ForeignKey(
        Kelas,
        on_delete=models.SET_NULL,
        null=True,
        related_name='siswa_list' # Tambahkan ini agar mudah panggil daftar siswa dari kelas
    )
    
    # Tambahan jenis kelamin (Minimalis & Berguna)
    JENIS_KELAMIN_CHOICES = [
        ('L', 'Laki-laki'),
        ('P', 'Perempuan'),
    ]
    jenis_kelamin = models.CharField(
        max_length=1, 
        choices=JENIS_KELAMIN_CHOICES, 
        default='L'
    )

    def __str__(self):
        # Pakai full_name atau username agar guru lebih mudah mengenali
        return f"{self.nis} - {self.user.get_full_name() or self.user.username}"

    def __str__(self):
        return f"{self.user.username} (Siswa)"


class Topik(models.Model):
    nama = models.CharField(max_length=100)
    urutan = models.IntegerField(default=1)

    def __str__(self):
        return self.nama

# PASTIKAN BAGIAN INI ADA DAN TULISANNYA 'Materi'
class Materi(models.Model):
    topik = models.ForeignKey(Topik, on_delete=models.CASCADE, related_name='materi')
    judul = models.CharField(max_length=200)
    konten_teks = models.TextField()
    file_pendukung = models.FileField(upload_to='materi_alpro/', blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.judul
    
class Tugas(models.Model):
    topik = models.ForeignKey(Topik, on_delete=models.CASCADE, related_name='tugas_list', null=True)
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField()
    deadline = models.DateTimeField()
    file_soal = models.FileField(upload_to='tugas_soal/', blank=True, null=True)

    def __str__(self):
        return self.judul

class PengumpulanTugas(models.Model):
    tugas = models.ForeignKey(Tugas, on_delete=models.CASCADE, related_name='pengumpulan')
    siswa = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file_jawaban = models.FileField(upload_to='jawaban_siswa/')
    catatan_siswa = models.TextField(blank=True, null=True)
    waktu_kirim = models.DateTimeField(auto_now_add=True)
    nilai = models.IntegerField(blank=True, null=True)

    def __str__(self):
        return f"{self.siswa.username} - {self.tugas.judul}"
    
# Pastikan ini ada di accounts/models.py
class Quiz(models.Model):
    JENIS_CHOICES = [
        ('PRE', 'Pre-Test'),
        ('POST', 'Post-Test'),
        ('BIASA', 'Latihan Biasa'),
    ]
    judul = models.CharField(max_length=255)
    topik = models.ForeignKey('Topik', on_delete=models.CASCADE)
    kelas = models.ForeignKey('Kelas', on_delete=models.CASCADE)
    jenis = models.CharField(max_length=10, choices=JENIS_CHOICES, default='BIASA')
    is_active = models.BooleanField(default=True)
    
    # Keterangan tambahan kalau Ika mau kasih instruksi khusus di tiap quiz
    instruksi = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"[{self.get_jenis_display()}] {self.judul} - {self.kelas.nama_kelas}"
    
class Pertanyaan(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='pertanyaan_list')
    teks_pertanyaan = models.TextField()
    
    # Pilihan jawaban
    opsi_a = models.CharField(max_length=255)
    opsi_b = models.CharField(max_length=255)
    opsi_c = models.CharField(max_length=255)
    opsi_d = models.CharField(max_length=255)
    opsi_e = models.CharField(max_length=255)
    
    # Jawaban yang benar (A, B, C, D, atau E)
    jawaban_benar = models.CharField(max_length=1, choices=(('A','A'), ('B','B'), ('C','C'), ('D','D'), ('E', 'E')))

    def __str__(self):
        return f"Soal: {self.teks_pertanyaan[:50]}..."

class HasilQuiz(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    siswa = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    skor = models.DecimalField(max_digits=5, decimal_places=2)
    waktu_selesai = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.siswa.username} - {self.quiz.judul}: {self.skor}"
    
class NilaiAkhir(models.Model):
    siswa = models.ForeignKey(User, on_delete=models.CASCADE, related_name='nilai_siswa')
    topik = models.ForeignKey('Topik', on_delete=models.CASCADE) # Sesuaikan nama model Topik/Materi kamu
    
    # 1. Nilai Kognitif (Dari Kuis Otomatis Web yang Opsi A-E tadi)
    nilai_pre_test = models.FloatField(null=True, blank=True, verbose_name="Nilai Pre-Test (Kognitif)")
    nilai_post_test = models.FloatField(null=True, blank=True, verbose_name="Nilai Post-Test (Kognitif)")
    
    # 2. Nilai Berpikir Komputasional / Skill Pemrograman (Dari Input Massal Spreadsheet Guru)
    nilai_pre_project = models.FloatField(null=True, blank=True, verbose_name="Nilai Pre-Project (Kertas/Awal)")
    nilai_post_project = models.FloatField(null=True, blank=True, verbose_name="Nilai Post-Project (Hasil Produk)")
    
    # Riwayat waktu update otomatis
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Bikin aturan biar satu siswa hanya punya SATU baris nilai per SATU topik/kompetensi
        unique_together = ('siswa', 'topik')
        verbose_name = "Rekap Nilai Akhir Siswa"
        verbose_name_plural = "Rekap Nilai Akhir Siswa"

    def __str__(self):
        return f"Nilai {self.siswa.username} - Topik: {self.topik.nama}"
    
class Kelompok(models.Model):
    nama_kelompok = models.CharField(max_length=255)
    proyek = models.ForeignKey(Tugas, on_delete=models.CASCADE)
    
    # --- TAMBAHAN BARU: HUBUNGKAN KE KELAS ---
    kelas = models.ForeignKey(
        Kelas, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True, 
        related_name='kelompok_kelas'
    )
    
    ketua = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='ketua_kelompok'
    )
    anggota = models.ManyToManyField(User, related_name='anggota_kelompok')
    skenario_masalah = models.TextField(blank=True, null=True)

    # --- TAHAP 1: ORIENTASI (Aktivitas Guru & Siswa) ---
    identifikasi_masalah = models.TextField(blank=True, null=True) 
    feedback_orientasi = models.TextField(blank=True, null=True)   

    # --- TAHAP 2: RUMUSAN MASALAH ---
    rumusan_masalah = models.TextField(blank=True, null=True)
    feedback_rumusan = models.TextField(blank=True, null=True)

    # --- TAHAP 3: ANALISIS (INDIKATOR) ---
    indikator_masalah = models.TextField(blank=True, null=True)
    sumber_belajar = models.TextField(blank=True, null=True) 
    feedback_analisis = models.TextField(blank=True, null=True)

    # --- TAHAP 4: PERENCANAAN ---
    jadwal_proyek = models.TextField(blank=True, null=True) 
    rencana_penyelesaian = models.TextField(blank=True, null=True)
    feedback_perencanaan = models.TextField(blank=True, null=True)

    # --- TAHAP 5: IMPLEMENTASI (KODE/COMPILER) ---
    kode_algoritma = models.TextField(blank=True, null=True)
    nilai_compiler = models.IntegerField(default=0)
    feedback_implementasi = models.TextField(blank=True, null=True)

    # --- STATUS PROGRESS ---
    tahap_sekarang = models.IntegerField(default=1) 
    is_approved = models.BooleanField(default=False) 

    def __str__(self):
        return f"{self.nama_kelompok} - {self.kelas.nama_kelas if self.kelas else 'Tanpa Kelas'}"
    
class DiskusiPjBL(models.Model):
    kelompok = models.ForeignKey(Kelompok, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pesan = models.TextField()
    tahap = models.IntegerField(default=1)  # 🔥 WAJIB ADA
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

class ProyekPjBL(models.Model):
    # Hubungkan ke Tugas agar tahu ini untuk topik apa
    tugas = models.OneToOneField(Tugas, on_delete=models.CASCADE, related_name='pjbl_setting', null=True)
    judul_proyek = models.CharField(max_length=200, null=True)
    
    # TAHAP 1: Skenario dari Guru
    skenario_masalah = models.TextField(help_text="Guru menyajikan masalah kontekstual di sini.")
    
    # Kriteria Penilaian (untuk Mini Compiler Tahap 5)
    kunci_jawaban = models.TextField(help_text="Keyword wajib ada, pisahkan dengan koma.")
    
    def __str__(self):
        return self.judul_proyek
    
class JawabanProyek(models.Model):  # Pastikan namanya sama persis!
    kelompok = models.ForeignKey(Kelompok, on_delete=models.CASCADE)
    tahap = models.IntegerField()
    teks_rumusan = models.TextField(null=True, blank=True)
    feedback = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"Jawaban {self.kelompok.nama_kelompok} - Tahap {self.tahap}"
    
# accounts/models.py
from django.db import models

class ImplementasiProyek(models.Model):
    kelompok = models.OneToOneField('Kelompok', on_delete=models.CASCADE, related_name='implementasi')
    kode_terakhir = models.TextField(default="# Tulis kode di sini...")
    bahasa_pemrograman = models.CharField(max_length=20, default='python')
    feedback_guru = models.TextField(blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Kode {self.kelompok.nama_kelompok}"

class PengumpulanProyek(models.Model):
    kelompok = models.OneToOneField('Kelompok', on_delete=models.CASCADE, related_name='pengumpulan')
    link_proyek = models.URLField(blank=True, null=True, help_text="Link GitHub/Demo")
    file_laporan = models.FileField(upload_to='laporan_pjbl/', blank=True, null=True)
    catatan_siswa = models.TextField(blank=True, null=True)
    nilai = models.IntegerField(blank=True, null=True)
    status = models.CharField(max_length=20, default='Draft') # Draft, Terkirim, Dinilai
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Final: {self.kelompok.nama_kelompok}"