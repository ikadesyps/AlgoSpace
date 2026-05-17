import requests
import random
from django.contrib import messages
from django.db import models as db_models
from django.db.models import Avg
import json
from django.utils import timezone
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from ..models import User,Kelas, Siswa, Materi, Topik, PengumpulanTugas, Quiz, Pertanyaan, HasilQuiz, Kelompok, DiskusiPjBL, Siswa, ProyekPjBL, JawabanProyek, ImplementasiProyek, NilaiAkhir, PengumpulanProyek
from django.forms import inlineformset_factory
from ..forms import PengumpulanTugasForm, TugasForm, MateriForm, QuizForm, PertanyaanForm

def get_sintaks_mapping(tahap):
    mapping = {
        1: {"no": 1, "nama": "Pertanyaan Mendasar"},
        2: {"no": 2, "nama": "Perencanaan Proyek"},
        3: {"no": 3, "nama": "Penyusunan Jadwal"},
        4: {"no": 4, "nama": "Pelaksanaan Proyek"},
        5: {"no": 5, "nama": "Evaluasi"},
        6: {"no": 6, "nama": "Refleksi"},
    }
    return mapping.get(tahap, {"no": "-", "nama": "-"})

@login_required
def guru_dashboard(request):
    # STATISTIK UTAMA
    total_materi = Materi.objects.count()
    total_tugas = Tugas.objects.count()
    total_quiz = Quiz.objects.count()
    total_tugas_terkumpul = PengumpulanTugas.objects.count()
    tugas_perlu_dinilai = PengumpulanTugas.objects.filter(nilai__isnull=True).count()

    pengumpulan_terbaru = (
        PengumpulanTugas.objects
        .select_related('siswa', 'tugas')
        .order_by('-waktu_kirim')[:5]
    )
    # RINGKASAN PROGRES PjBL
    total_kelompok = Kelompok.objects.count()
    if total_kelompok > 0:
        total_tahap = sum(k.tahap_sekarang for k in Kelompok.objects.all())
        # Dibagi 6 karena sekarang menggunakan 6 sintaks
        progres_rata_rata = (total_tahap / (total_kelompok * 6)) * 100
    else:
        progres_rata_rata = 0

    # DATA GRAFIK NILAI SISWA
    rata_nilai = (
        PengumpulanTugas.objects
        .filter(nilai__isnull=False)
        .values('siswa__username')
        .annotate(rata=Avg('nilai'))
        .order_by('-rata')[:5]
    )

    labels = [item['siswa__username'] for item in rata_nilai]
    data = [round(item['rata'], 2) for item in rata_nilai]

    # CONTEXT FINAL
    context = {
        'total_materi': total_materi,
        'total_tugas': total_tugas,
        'total_quiz': total_quiz,
        'total_tugas_terkumpul': total_tugas_terkumpul,
        'tugas_perlu_dinilai': tugas_perlu_dinilai,
        'pengumpulan_terbaru': pengumpulan_terbaru,

        # Card PjBL
        'total_kelompok': total_kelompok,
        'progres_rata_rata': round(progres_rata_rata, 1),

        # Chart
        'chart_labels': json.dumps(labels),
        'chart_data': json.dumps(data),
    }

    return render(request, 'dashboard/guru/index.html', context)

@login_required
def detail_kelas(request, kelas_id):
    kelas = get_object_or_404(Kelas, id=kelas_id)
    # Ganti 'user__first_name' jadi 'user__username'
    daftar_siswa = Siswa.objects.filter(kelas=kelas).order_by('user__username')
    
    context = {
        'kelas': kelas,
        'daftar_siswa': daftar_siswa,
    }
    return render(request, 'dashboard/guru/detail_kelas.html', context)

@login_required
def daftar_siswa_guru(request):
    # Pastikan 'Kelas' di sini sudah di-import di atas
    semua_kelas = Kelas.objects.all().order_by('tingkat', 'nama_kelas')
    context = {
        'semua_kelas': semua_kelas,
    }
    return render(request, 'dashboard/guru/daftar_kelas.html', context)

@login_required
def siswa_dashboard(request):
    total_materi = Materi.objects.count()
    total_tugas = Tugas.objects.count()
    total_quiz = Quiz.objects.count()
    tugas_selesai = PengumpulanTugas.objects.filter(siswa=request.user).count()
    quiz_selesai = HasilQuiz.objects.filter(siswa=request.user).count()

    tugas_baru = Tugas.objects.exclude(pengumpulan__siswa=request.user).order_by('-id')[:3]
    quiz_baru = Quiz.objects.exclude(hasilquiz__siswa=request.user).order_by('-id')[:3]
    
    # AMBIL DATA KELOMPOK SISWA 
    kelompok_siswa = Kelompok.objects.filter(
        db_models.Q(ketua=request.user) | db_models.Q(anggota=request.user)
    ).select_related('proyek').prefetch_related('anggota').first()
    context = {
        'total_materi': total_materi,
        'total_tugas_quiz': total_tugas + total_quiz,
        'sudah_selesai': tugas_selesai + quiz_selesai,
        'tugas_baru': tugas_baru,
        'quiz_baru': quiz_baru,
        'materi_terbaru': Materi.objects.order_by('-id')[:2],
        'kelompok_siswa': kelompok_siswa,
    }
    return render(request, 'dashboard/siswa/index.html', context)

# Halaman Materi untuk Guru
@login_required
def guru_materi(request):
    materi_list = Materi.objects.all().order_by('topik__urutan')
    return render(request, 'dashboard/guru/materi.html', {'materi_list': materi_list})

@login_required
def guru_tambah_materi(request):
    if request.method == 'POST':
        # GUNAKAN MateriForm, bukan Materi
        form = MateriForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('guru_materi')
    else:
        form = MateriForm() # GUNAKAN MateriForm
        
    return render(request, 'dashboard/guru/tambah_materi.html', {'form': form})
@login_required
def guru_edit_materi(request, pk):
    materi = Materi.objects.get(pk=pk)
    if request.method == 'POST':
        # GUNAKAN MateriForm
        form = MateriForm(request.POST, request.FILES, instance=materi)
        if form.is_valid():
            form.save()
            return redirect('guru_materi')
    else:
        form = MateriForm(instance=materi) # GUNAKAN MateriForm
    return render(request, 'dashboard/guru/tambah_materi.html', {'form': form, 'edit_mode': True})
@login_required
def guru_hapus_materi(request, pk):
    if request.method == 'POST':
        materi = Materi.objects.get(pk=pk)
        materi.delete()
    return redirect('guru_materi')

# Halaman Materi untuk Siswa
@login_required
def siswa_materi(request):
    materi_list = Materi.objects.all().order_by('topik__urutan')
    return render(request, 'dashboard/siswa/materi.html', {'materi_list': materi_list})

from ..models import Materi, Topik, Tugas, PengumpulanTugas

# Halaman Tugas untuk Guru
@login_required
def guru_tugas(request):
    tugas_list = Tugas.objects.all().order_by('-deadline')
    return render(request, 'dashboard/guru/tugas.html', {'tugas_list': tugas_list})

# Halaman Tugas untuk Siswa
@login_required
def siswa_tugas(request):
    tugas_list = Tugas.objects.all().order_by('-deadline')
    
    tugas_selesai = PengumpulanTugas.objects.filter(siswa=request.user).values_list('tugas_id', flat=True)
    
    context = {
        'tugas_list': tugas_list,
        'tugas_selesai': tugas_selesai,
    }
    return render(request, 'dashboard/siswa/tugas.html', context)

@login_required
def guru_tambah_tugas(request):
    if request.method == 'POST':
        # TAMBAHKAN request.FILES di sini agar file soal ditangkap
        form = TugasForm(request.POST, request.FILES) 
        if form.is_valid():
            form.save()
            return redirect('guru_tugas')
    else:
        form = TugasForm()
    
    return render(request, 'dashboard/guru/tambah_tugas.html', {'form': form})

@login_required
def siswa_submit_tugas(request, tugas_id):
    tugas = get_object_or_404(Tugas, id=tugas_id)
    # Cari apakah siswa sudah pernah mengumpulkan tugas ini sebelumnya
    pengumpulan = PengumpulanTugas.objects.filter(tugas=tugas, siswa=request.user).first()
    
    if request.method == 'POST':
        # Ambil file dari input HTML (name="file_tugas")
        file_siswa = request.FILES.get('file_tugas') 
        # Ambil catatan dari textarea HTML (name="catatan")
        pesan_siswa = request.POST.get('catatan')

        if file_siswa:
            if pengumpulan:
                # Jika sudah ada, kita update (revisi)
                pengumpulan.file_jawaban = file_siswa  # SESUAI MODEL: file_jawaban
                pengumpulan.catatan_siswa = pesan_siswa # SESUAI MODEL: catatan_siswa
                pengumpulan.waktu_kirim = timezone.now()
                pengumpulan.save()
            else:
                # Jika belum ada, kita buat baru
                PengumpulanTugas.objects.create(
                    tugas=tugas,
                    siswa=request.user,
                    file_jawaban=file_siswa,   # SESUAI MODEL: file_jawaban
                    catatan_siswa=pesan_siswa  # SESUAI MODEL: catatan_siswa
                )
            return redirect('siswa_tugas')
        else:
            from django.contrib import messages
            messages.error(request, "Silakan pilih file terlebih dahulu!")
    
    return render(request, 'dashboard/siswa/submit_tugas.html', {
        'tugas': tugas,
        'pengumpulan': pengumpulan
    })

# Tambahkan fungsi ini untuk Edit, Hapus, dan Lihat Pengumpulan
@login_required
def guru_edit_tugas(request, pk):
    tugas = Tugas.objects.get(pk=pk)
    if request.method == 'POST':
        # instance=tugas sangat penting agar Django mengupdate data yang sudah ada
        form = TugasForm(request.POST, request.FILES, instance=tugas)
        if form.is_valid():
            form.save()
            return redirect('guru_tugas')
    else:
        form = TugasForm(instance=tugas)
    
    return render(request, 'dashboard/guru/tambah_tugas.html', {
        'form': form,
        'edit_mode': True,
        'tugas': tugas
    })

@login_required
def guru_hapus_tugas(request, pk):
    if request.method == 'POST':
        tugas = Tugas.objects.get(pk=pk)
        tugas.delete()
    return redirect('guru_tugas')

@login_required
def guru_lihat_pengumpulan(request, pk):
    tugas = Tugas.objects.get(pk=pk)
    # Mengambil semua jawaban siswa untuk tugas ini
    daftar_pengumpulan = PengumpulanTugas.objects.filter(tugas=tugas).select_related('siswa')
    return render(request, 'dashboard/guru/lihat_pengumpulan.html', {
        'tugas': tugas,
        'daftar_pengumpulan': daftar_pengumpulan
    })

@login_required
def guru_beri_nilai(request, pk):
    pengumpulan = get_object_or_404(PengumpulanTugas, pk=pk)
    
    if request.method == 'POST':
        nilai_input = request.POST.get('nilai')
        if nilai_input:
            pengumpulan.nilai = int(nilai_input)
            pengumpulan.save()
            # Kembali ke halaman daftar pengumpulan tugas tersebut
            return redirect('guru_lihat_pengumpulan', pk=pengumpulan.tugas.pk)
            
    return render(request, 'dashboard/guru/beri_nilai.html', {'p': pengumpulan})

# --- FUNGSI BARU UNTUK GURU ---

@login_required
def guru_quiz(request):
    quiz_list = Quiz.objects.all().select_related('topik')
    return render(request, 'dashboard/guru/quiz.html', {'quiz_list': quiz_list})

@login_required
def guru_tambah_quiz(request):
    PertanyaanFormSet = inlineformset_factory(
        Quiz, Pertanyaan, form=PertanyaanForm, 
        extra=1, can_delete=True
    )
    if request.method == 'POST':
        form = QuizForm(request.POST)
        formset = PertanyaanFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            quiz = form.save()
            instances = formset.save(commit=False)
            for instance in instances:
                instance.quiz = quiz
                instance.save()
            return redirect('guru_quiz')
    else:
        form = QuizForm()
        formset = PertanyaanFormSet()
    return render(request, 'dashboard/guru/tambah_quiz.html', {'form': form, 'formset': formset})

# Pastikan logika pengerjaan kuis siswa kamu di dashboard.py otomatis menyimpan seperti ini:

def siswa_submit_quiz(request, quiz_id):
    if request.method == 'POST':
        # 1. (Logika kamu yang sudah ada untuk menghitung jawaban benar/salah siswa)
        # Misal hasil perhitungan skor siswa adalah: skor_akhir (0 - 100)
        skor_akhir = hitung_skor_kamu_di_sini 
        
        # 2. Ambil quiz untuk tahu ini kuis jenis apa (Pre-Test atau Post-Test)
        # Serta ambil topik/kompetensinya (misal: Pemrograman Dasar)
        quiz = Quiz.objects.get(id=quiz_id)
        jenis_tes = quiz.jenis_tes  # Misal field-nya menyimpan teks 'PRE' atau 'POST'
        topik_kompetensi = quiz.topik 
        
        # 3. AUTOMATION POINT: Cari atau buat baris NilaiAkhir untuk siswa ini
        nilai_akhir, created = NilaiAkhir.objects.get_or_create(
            siswa=request.user,
            topik=topik_kompetensi
        )
        
        # 4. Masukkan skor kuis secara otomatis berdasarkan tipe kuis yang dikerjakan
        if jenis_tes == 'PRE':
            nilai_akhir.nilai_pre_test = skor_akhir
        elif jenis_tes == 'POST':
            nilai_akhir.nilai_post_test = skor_akhir
            
        nilai_akhir.save() # Nilai tersimpan secara otomatis!
        
        return redirect('siswa_nilai')
    
@login_required
def rekap_nilai(request):
    # Mengambil semua data nilai, sekalian mengurutkan berdasarkan nama siswa
    daftar_nilai = NilaiAkhir.objects.all().select_related('siswa', 'topik').order_by('siswa__username')
    
    context = {
        'daftar_nilai': daftar_nilai,
    }
    return render(request, 'dashboard/guru/rekap_nilai.html', context)

# --- FUNGSI BARU UNTUK SISWA ---

@login_required
def siswa_quiz(request):
    quizzes = Quiz.objects.all().select_related('topik')
    # Cek kuis yang sudah dikerjakan
    sudah_dikerjakan = HasilQuiz.objects.filter(siswa=request.user).values_list('quiz_id', flat=True)
    return render(request, 'dashboard/siswa/quiz_list.html', {
        'quizzes': quizzes,
        'sudah_dikerjakan': sudah_dikerjakan
    })

@login_required
def siswa_kerjakan_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    pertanyaan_list = quiz.pertanyaan_list.all()
    
    if request.method == 'POST':
        skor = 0
        total_soal = pertanyaan_list.count()
        for p in pertanyaan_list:
            jawaban_siswa = request.POST.get(f'soal_{p.id}')
            if jawaban_siswa == p.jawaban_benar:
                skor += 1
        
        nilai_akhir = (skor / total_soal) * 100 if total_soal > 0 else 0
        HasilQuiz.objects.create(quiz=quiz, siswa=request.user, skor=nilai_akhir)
        return redirect('siswa_quiz')

    return render(request, 'dashboard/siswa/kerjakan_quiz.html', {
        'quiz': quiz,
        'pertanyaan_list': pertanyaan_list
    })


@login_required
def guru_edit_quiz(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    # Gunakan extra=0 agar tidak muncul form kosong tambahan saat edit
    PertanyaanFormSet = inlineformset_factory(
        Quiz, Pertanyaan, form=PertanyaanForm, 
        extra=0, can_delete=True
    )

    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        formset = PertanyaanFormSet(request.POST, instance=quiz)
        
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            # BARIS PENTING: Ini yang membuat halaman berpindah setelah simpan
            return redirect('guru_quiz') 
    else:
        form = QuizForm(instance=quiz)
        formset = PertanyaanFormSet(instance=quiz)
    
    # Jika method GET (baru buka halaman) atau form tidak valid, dia akan ke sini
    return render(request, 'dashboard/guru/tambah_quiz.html', {
        'form': form, 
        'formset': formset, 
        'edit_mode': True
    })
@login_required
def guru_hapus_quiz(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if request.method == 'POST':
        quiz.delete()
    return redirect('guru_quiz')

@login_required
def guru_hasil_quiz(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    # Mengambil semua siswa yang sudah mengerjakan kuis ini
    hasil_list = HasilQuiz.objects.filter(quiz=quiz).select_related('siswa').order_by('-skor')
    return render(request, 'dashboard/guru/hasil_quiz.html', {'quiz': quiz, 'hasil_list': hasil_list})

@login_required
def guru_input_nilai_massal(request):
    # 🌟 PERBAIKAN: Kita taruh import model di paling atas fungsi agar dibaca global
    from accounts.models import Kelas, Topik, User, NilaiAkhir

    if request.method == 'POST':
        kelas_id = request.POST.get('kelas_id') or request.GET.get('kelas')
        topik_id = request.POST.get('topik_id') or request.GET.get('topik')
        
        for key, value in request.POST.items():
            if key.startswith('nilai_'):
                siswa_id = key.split('_')[1]
                if value != '':
                    # Sekarang NilaiAkhir di sini sudah pasti dikenali Django!
                    nilai_obj, created = NilaiAkhir.objects.get_or_create(
                        siswa_id=siswa_id,
                        topik_id=topik_id
                    )
                    nilai_obj.nilai_pre_project = float(value)
                    nilai_obj.save()

        messages.success(request, "🎉 Selamat Ika, semua nilai kelas berhasil disimpan ke data skripsi!")
        return redirect(f'/accounts/guru/input-nilai-massal/?kelas={kelas_id}&topik={topik_id}')
        
    # --- LOGIKA GET: Menampilkan Siswa ---
    kelas_id = request.GET.get('kelas')
    topik_id = request.GET.get('topik')

    daftar_kelas = Kelas.objects.all()
    daftar_topik = Topik.objects.all()
    daftar_siswa = []

    if kelas_id and topik_id:
        # Mengambil User dengan role 'siswa' (huruf kecil sesuai pilihan modelmu)
        daftar_siswa = User.objects.filter(
            role='siswa', 
            siswa__kelas_id=kelas_id
        ).distinct()

        # Memasukkan nilai lama yang sudah tersimpan agar tampil kembali di spreadsheet
        for s in daftar_siswa:
            nilai_exist = NilaiAkhir.objects.filter(siswa=s, topik_id=topik_id).first()
            if nilai_exist:
                s.nilai_sekarang = nilai_exist.nilai_pre_project
            else:
                s.nilai_sekarang = ''

    context = {
        'daftar_kelas': daftar_kelas,
        'daftar_topik': daftar_topik,
        'daftar_siswa': daftar_siswa,
        'kelas_terpilih': kelas_id,
        'topik_terpilih': topik_id,
    }

    return render(request, 'dashboard/guru/input_nilai_massal.html', context)

@login_required
def siswa_nilai(request):
    # Mengambil pengumpulan tugas yang sudah ada nilainya maupun yang belum
    nilai_tugas = PengumpulanTugas.objects.filter(siswa=request.user).select_related('tugas').order_by('-id')
    
    # Mengambil hasil quiz
    nilai_quiz = HasilQuiz.objects.filter(siswa=request.user).select_related('quiz').order_by('-id')
    
    context = {
        'nilai_tugas': nilai_tugas,
        'nilai_quiz': nilai_quiz,
    }
    return render(request, 'dashboard/siswa/nilai.html', context)

@login_required
def guru_kelola_kelompok(request):
    proyek_list = Tugas.objects.all()
    # Pastikan nama variabel 'semua_kelompok' agar sinkron dengan template HTML
    semua_kelompok = Kelompok.objects.select_related('ketua', 'proyek').prefetch_related('anggota').all().distinct()
    
    return render(request, 'dashboard/guru/kelola_kelompok.html', {
        'proyek_list': proyek_list,
        'semua_kelompok': semua_kelompok  # Nama key harus sama dengan di {% for k in ... %}
    })

@login_required
def bagi_kelompok_otomatis(request):
    if request.method == 'POST':
        proyek_id = request.POST.get('proyek_id')
        proyek = get_object_or_404(Tugas, id=proyek_id)
        kelas_id = request.POST.get('kelas_id')
        
        # Hapus kelompok lama untuk proyek ini (Opsional, hati-hati!)
        Kelompok.objects.filter(proyek=proyek).delete() 

        # 1. Seleksi Calon Ketua (Berdasarkan Nilai Quiz)
        top_users_ids = HasilQuiz.objects.values('siswa').annotate(
            rata_skor=db_models.Avg('skor')
        ).order_by('-rata_skor')[:2].values_list('siswa', flat=True)
        
        para_ketua = list(User.objects.filter(id__in=top_users_ids, role__iexact='siswa'))
        
        # 2. Siswa Biasa (Anggota)
        ketua_ids = [k.id for k in para_ketua]
        siswa_biasa = list(User.objects.filter(role__iexact='siswa').exclude(id__in=ketua_ids))
        
        import random
        random.shuffle(siswa_biasa)

        # 3. Buat Master Soal PjBL (Sekali saja per Tugas)
        # Ini agar tugas biasa tidak tercampur dengan PjBL
        pjbl_master, _ = ProyekPjBL.objects.get_or_create(
            tugas=proyek,
            defaults={
                'judul_proyek': proyek.judul,
                'skenario_masalah': "Skenario belum diatur oleh guru.",
                'kunci_jawaban': "print, if, else"
            }
        )

        # 4. Loop Pembuatan Kelompok
        total_kelompok = len(para_ketua)
        for i, ketua in enumerate(para_ketua):
            klp = Kelompok.objects.create(
                nama_kelompok=f"Kelompok {i+1} - {proyek.judul}",
                proyek=proyek,
                ketua=ketua,
                tahap_sekarang=1 # Mulai dari tahap orientasi
            )
            
            # Bagi anggota secara merata
            batch_size = len(siswa_biasa) // total_kelompok
            start_idx = i * batch_size
            end_idx = None if i == total_kelompok - 1 else (i + 1) * batch_size
            
            batch_anggota = siswa_biasa[start_idx:end_idx]
            batch_anggota.append(ketua)
            klp.anggota.set(batch_anggota)

            # BUAT TEMPAT KODE (Hanya untuk Proyek)
            ImplementasiProyek.objects.get_or_create(kelompok=klp)

        messages.success(request, f"Berhasil membagi kelompok untuk Proyek: {proyek.judul}")
        return redirect('guru_kelola_kelompok')

    tugas_list = Tugas.objects.all()
    kelas_list = Kelas.objects.all()

    context = {
        'tugas_list': tugas_list,
        'kelas_list': Kelas.objects.all(),
    }
    return render(request, 'dashboard/guru/tambah_kelompok_auto.html', context)

@login_required
def hapus_semua_kelompok(request):
    if request.user.role != 'guru':
        return redirect('home')

    if request.method == 'POST':
        Kelompok.objects.all().delete()
        # Bersihkan memory browser tentang ID kelompok sebelumnya
        if 'active_kelompok_monitoring' in request.session:
            del request.session['active_kelompok_monitoring']
        
        messages.success(request, "Semua data kelompok dibersihkan!")
    
    return redirect('guru_kelola_kelompok')

# --- BAGIAN SISWA: DAFTAR PROYEK (Pintu Masuk Utama) ---

@login_required
def daftar_proyek_pjbl(request):
    """Halaman agar siswa bisa melihat daftar proyek/kelompok yang ia ikuti"""
    # Mengambil semua kelompok dimana siswa ini jadi anggota/ketua
    kelompok_saya = Kelompok.objects.filter(
        db_models.Q(ketua=request.user) | db_models.Q(anggota=request.user)
    ).select_related('proyek').distinct()
    
    return render(request, 'dashboard/siswa/daftar_proyek.html', {
        'kelompok_saya': kelompok_saya
    })

@login_required
def forum_diskusi(request, kelompok_id):
    kelompok = get_object_or_404(Kelompok, id=kelompok_id)

    tahap = kelompok.tahap_sekarang  # 🔥 penting

    pjbl = ProyekPjBL.objects.filter(tugas=kelompok.proyek).first()

    if not pjbl:
        pjbl = ProyekPjBL.objects.create(
            tugas=kelompok.proyek,
            judul_proyek=kelompok.proyek.judul,
            skenario_masalah="Skenario belum diatur oleh guru."
        )

    # 🔥 HANDLE CHAT
    if request.method == 'POST':
        pesan = request.POST.get('pesan')
        if pesan:
            DiskusiPjBL.objects.create(
                kelompok=kelompok,
                user=request.user,
                pesan=pesan,
                tahap=tahap
            )
        return redirect('forum_diskusi', kelompok_id=kelompok.id)

    # 🔥 FILTER SESUAI TAHAP
    pesan_pesan = DiskusiPjBL.objects.filter(
        kelompok=kelompok,
        tahap=tahap
    ).order_by('created_at')

    context = {
        'kelompok': kelompok,
        'pjbl': pjbl,
        'pesan_pesan': pesan_pesan,
        'tahap_aktif': tahap,
    }

    return render(request, 'dashboard/siswa/diskusi_kelompok.html', context)

@login_required
def pantau_diskusi(request, kelompok_id):
    if request.user.role != 'guru':
        return redirect('siswa_dashboard')

    kelompok = get_object_or_404(Kelompok, id=kelompok_id)
    tahap = kelompok.tahap_sekarang

    pjbl = ProyekPjBL.objects.filter(tugas=kelompok.proyek).first()

    pesan_pesan = DiskusiPjBL.objects.filter(
        kelompok=kelompok,
        tahap=tahap
    ).order_by('created_at')

    if request.method == 'POST':
        pesan_guru = request.POST.get('pesan_guru')
        if pesan_guru:
            DiskusiPjBL.objects.create(
                kelompok=kelompok,
                user=request.user,
                pesan=pesan_guru,
                tahap=tahap
            )

        feedback_formal = request.POST.get('feedback_formal')
        if feedback_formal:
            pjbl.feedback_guru = feedback_formal
            pjbl.save()

        return redirect('pantau_diskusi', kelompok_id=kelompok_id)

    return render(request, 'dashboard/guru/pantau_diskusi.html', {
        'kelompok': kelompok,
        'pesan_pesan': pesan_pesan,
        'pjbl': pjbl
    })

@login_required
def tahap_siswa(request, tahap_id):
    # 1. Cari kelompok (Ketua atau Anggota)
    kelompok = Kelompok.objects.filter(
        db_models.Q(ketua=request.user) | db_models.Q(anggota=request.user)
    ).first()

    if not kelompok:
        messages.error(request, "Kelompok tidak ditemukan!")
        return redirect('siswa_dashboard')

    # 2. Proteksi: Jangan biarkan siswa lompat ke tahap yang belum dibuka
    if tahap_id > kelompok.tahap_sekarang:
        return redirect('tahap_siswa', tahap_id=kelompok.tahap_sekarang)

    # 3. Ambil/Buat data jawaban untuk tahap spesifik ini
    jawaban, _ = JawabanProyek.objects.get_or_create(
        kelompok=kelompok,
        tahap=tahap_id
    )

    pjbl = ProyekPjBL.objects.filter(tugas=kelompok.proyek).first()
    output = None
    input_data = ""
    
    if request.method == 'POST':
        # AMBIL INPUT UMUM
        isi = request.POST.get('jawaban_siswa', '')

        # --- LOGIKA KHUSUS TAHAP 4 (COMPILER C++) ---
        if tahap_id == 4:
            jawaban.teks_rumusan = isi
            jawaban.save()
            
            if 'run' in request.POST:
                input_data = request.POST.get('input_siswa', '')
                try:
                    url = "https://emkc.org/api/v2/piston/execute"
                    payload = {
                        "language": "cpp",
                        "version": "10.2.0",
                        "files": [{"content": isi}],
                        "stdin": input_data
                    }
                    response = requests.post(url, json=payload, timeout=10)
                    data = response.json()
                    output = data.get('run', {}).get('output', 'Program selesai tanpa output.')
                    if data.get('run', {}).get('stderr'):
                        output = data['run']['stderr']
                except Exception as e:
                    output = f"❌ Koneksi API Gagal: {str(e)}"
                
                # Render khusus untuk Run Tahap 4 agar output muncul
                context = {
                    'kelompok': kelompok, 'pjbl': pjbl, 'jawaban': jawaban,
                    'pesan_pesan': DiskusiPjBL.objects.filter(kelompok=kelompok, tahap=tahap_id).order_by('created_at'),
                    'output': output, 'input_siswa': input_data,
                }
                return render(request, 'dashboard/siswa/tahap4.html', context)

        # --- LOGIKA KHUSUS TAHAP 5 (EVALUASI) ---
        elif tahap_id == 5:
            hasil = request.POST.get('hasil', '')
            kelebihan = request.POST.get('kelebihan', '')
            kekurangan = request.POST.get('kekurangan', '')
            isi = f"HASIL:\n{hasil}\n\nKELEBIHAN:\n{kelebihan}\n\nKEKURANGAN:\n{kekurangan}"

        # --- LOGIKA KHUSUS TAHAP 6 (PRESENTASI) ---
        elif tahap_id == 6:
            ringkasan = request.POST.get('ringkasan', '')
            refleksi = request.POST.get('refleksi', '')
            link = request.POST.get('link', '')
            isi = f"RINGKASAN:\n{ringkasan}\n\nREFLEKSI:\n{refleksi}\n\nLINK:\n{link}"

        # --- SIMPAN PROGRES ---
        if isi:
            jawaban.teks_rumusan = isi
            jawaban.save()

        # --- LOGIKA PINDAH TAHAP ---
        if 'submit' in request.POST or 'btn_lanjut' in request.POST:
            if not isi and tahap_id != 4:
                messages.warning(request, "Jawaban tidak boleh kosong!")
            else:
                if kelompok.tahap_sekarang == tahap_id:
                    kelompok.tahap_sekarang += 1
                    kelompok.save()
                
                # --- PERBAIKAN DI SINI ---
                if tahap_id == 6:
                    # Jika sudah tahap terakhir (6), lempar ke dashboard
                    messages.success(request, "🎉 Selamat! Proyek kelompok kalian telah selesai dan berhasil dikirim.")
                    return redirect('siswa_dashboard') # Pastikan name url dashboard-mu benar
                else:
                    # Jika belum tahap 6, lanjut ke tahap berikutnya
                    messages.success(request, f"Tahap {tahap_id} berhasil diselesaikan!")
                    return redirect('tahap_siswa', tahap_id=kelompok.tahap_sekarang)
                
    # --- LOGIKA PEMISAH TEKS (TAMPILKAN DATA KE KOTAK) ---
    hasil_val = kelebihan_val = kekurangan_val = ""
    ringkasan_text = refleksi_text = link_text = ""
    teks = jawaban.teks_rumusan if jawaban.teks_rumusan else ""

    if tahap_id == 5 and teks:
        try:
            if "HASIL:" in teks and "KELEBIHAN:" in teks:
                hasil_val = teks.split("HASIL:")[1].split("KELEBIHAN:")[0].strip()
            if "KELEBIHAN:" in teks and "KEKURANGAN:" in teks:
                kelebihan_val = teks.split("KELEBIHAN:")[1].split("KEKURANGAN:")[0].strip()
            if "KEKURANGAN:" in teks:
                kekurangan_val = teks.split("KEKURANGAN:")[1].strip()
        except: hasil_val = teks
        
    elif tahap_id == 6 and teks:
        try:
            if "RINGKASAN:" in teks and "REFLEKSI:" in teks:
                ringkasan_text = teks.split("RINGKASAN:")[1].split("REFLEKSI:")[0].strip()
            if "REFLEKSI:" in teks and "LINK:" in teks:
                refleksi_text = teks.split("REFLEKSI:")[1].split("LINK:")[0].strip()
            if "LINK:" in teks:
                link_text = teks.split("LINK:")[1].strip()
        except: ringkasan_text = teks

    # 4. Context Final
    context = {
        'kelompok': kelompok,
        'pjbl': pjbl,
        'jawaban': jawaban,
        'pesan_pesan': DiskusiPjBL.objects.filter(kelompok=kelompok, tahap=tahap_id).order_by('created_at'),
        'output': output,
        'hasil_val': hasil_val, 'kelebihan_val': kelebihan_val, 'kekurangan_val': kekurangan_val,
        'ringkasan_text': ringkasan_text, 'refleksi_text': refleksi_text, 'link_text': link_text,
    }
    return render(request, f'dashboard/siswa/tahap{tahap_id}.html', context)

@login_required
def siswa_kelompok(request):
    # Langsung cari berdasarkan request.user karena anggota adalah ManyToMany ke User
    kelompok_saya = Kelompok.objects.filter(anggota=request.user)
    
    return render(request, 'dashboard/siswa/kelompok_list.html', {
        'kelompok_saya': kelompok_saya
    })

@login_required
def tambah_kelompok_manual(request):
    if request.user.role != 'guru':
        return redirect('home')

    if request.method == 'POST':
        proyek_id = request.POST.get('proyek_id')
        nama_kelompok = request.POST.get('nama_kelompok')
        ketua_id = request.POST.get('ketua_id')
        anggota_ids = request.POST.getlist('anggota_ids')

        proyek = get_object_or_404(Tugas, id=proyek_id)
        ketua = get_object_or_404(User, id=ketua_id)
        
        # Ambil data siswa untuk mendapatkan kelas si ketua
        siswa_ketua = get_object_or_404(Siswa, user=ketua)

        # 1. Buat Kelompok
        klp = Kelompok.objects.create(
            nama_kelompok=nama_kelompok,
            proyek=proyek,
            kelas=siswa_ketua.kelas,  # Ini yang bikin aman per kelas
            ketua=ketua,
            tahap_sekarang=1
        )

        # 2. Set Anggota (Ketua otomatis jadi anggota juga)
        semua_anggota = list(set(anggota_ids + [str(ketua_id)]))
        klp.anggota.set(semua_anggota)

        # 3. Buat tempat koding (Wajib biar compiler Tahap 4 jalan)
        ImplementasiProyek.objects.get_or_create(kelompok=klp)

        messages.success(request, f"Kelompok {nama_kelompok} berhasil dibuat secara manual!")
        return redirect('guru_kelola_kelompok')

    # Data untuk dropdown di form
    context = {
        'tugas_list': Tugas.objects.all(),
        'semua_siswa': User.objects.filter(role__iexact='siswa').select_related('siswa__kelas').order_by('username'),
    }
    return render(request, 'dashboard/guru/tambah_kelompok_manual.html', context)

# --- BAGIAN SISWA: UJI ALGORITMA ---
@login_required
def uji_algoritma(request, kelompok_id):
    kelompok = get_object_or_404(Kelompok, id=kelompok_id)
    pjbl, _ = ProyekPjBL.objects.get_or_create(kelompok=kelompok)

    if request.method == "POST":
        # 1. CEK PEMBATASAN
        if pjbl.jumlah_submit >= 3:
            messages.error(request, "Gagal! Batas maksimal 3x pengiriman sudah habis.")
            return redirect('forum_diskusi', kelompok_id=kelompok.id)

        kode = request.POST.get('kode', '')
        pjbl.kode_kelompok = kode
        
        # 2. LOGIKA PENILAIAN OTOMATIS
        # Bersihkan list kunci (hapus spasi kosong)
        kunci = [k.strip().upper() for k in pjbl.kunci_jawaban.split(',') if k.strip()]
        ditemukan = 0
        feedback_list = []
        
        if kunci:
            for k in kunci:
                if k in kode.upper():
                    ditemukan += 1
                    feedback_list.append(f"✔ '{k}' ditemukan.")
                else:
                    feedback_list.append(f"✘ '{k}' tidak ada.")
            
            # Hitung skor lebih akurat
            skor_akhir = (ditemukan / len(kunci)) * 100
        else:
            skor_akhir = 0
            feedback_list.append("Info: Kunci jawaban belum diatur oleh guru.")
        
        # 3. UPDATE DATA & KUOTA
        pjbl.nilai_otomatis = round(skor_akhir) # Skor jadi bulat (misal 100)
        pjbl.feedback_sistem = "\n".join(feedback_list)
        pjbl.jumlah_submit += 1
        pjbl.save()
        
        # Beri info skor ke siswa
        messages.info(request, f"Skor otomatis: {pjbl.nilai_otomatis}/100")
        messages.success(request, f"Berhasil dikirim! Sisa kesempatan: {3 - pjbl.jumlah_submit}")
        
        return redirect('forum_diskusi', kelompok_id=kelompok.id)
# --- BAGIAN GURU: MONITORING ---
@login_required
def monitoring_redirect(request, tahap_id): # Gunakan tahap_id agar sesuai URL
    kelompok_list = Kelompok.objects.all()
    monitoring_list = []

    for k in kelompok_list:
        # Cek apakah ada jawaban di tahap tersebut
        ada = JawabanProyek.objects.filter(kelompok=k, tahap=tahap_id).exists()
        if ada:
            monitoring_list.append(k)

    context = {
        'monitoring_list': monitoring_list,
        'tahap_filter': tahap_id,
        'sintaks': get_sintaks_mapping(tahap_id)
    }

    # Arahkan ke template monitoring_pjbl.html (karena monitoring_tahap.html tidak ada)
    return render(request, 'dashboard/guru/monitoring_pjbl.html', context)

@login_required
def guru_monitoring_pjbl(request):
    if request.user.role != 'guru':
        return redirect('siswa_dashboard')

    # Mengambil semua kelompok untuk ditampilkan di tabel utama
    monitoring_list = Kelompok.objects.select_related('proyek', 'ketua').all()
    
    return render(request, 'dashboard/guru/monitoring_pjbl.html', {
        'monitoring_list': monitoring_list
    })

def guru_orientasi_detail(request, kelompok_id):
    kelompok = get_object_or_404(Kelompok, id=kelompok_id)

    # 🔥 Ambil konfigurasi PjBL yang benar
    pjbl = ProyekPjBL.objects.filter(tugas=kelompok.proyek).first()

    if not pjbl:
        messages.error(request, "Setting PjBL belum dibuat!")
        return redirect('guru_monitoring_pjbl')

    if request.method == 'POST':

        # =========================
        # SIMPAN SKENARIO
        # =========================
        if 'btn_simpan_skenario' in request.POST:
            skenario_input = request.POST.get('skenario')

            if not skenario_input:
                messages.warning(request, "Skenario tidak boleh kosong!")
            else:
                pjbl.skenario_masalah = skenario_input
                pjbl.save()
                messages.success(request, "Skenario berhasil disimpan!")

        # =========================
        # VALIDASI
        # =========================
        elif 'btn_acc' in request.POST:
            kelompok.is_approved = True
            kelompok.tahap_sekarang = 2
            kelompok.save()

            messages.success(request, f"{kelompok.nama_kelompok} lanjut ke Tahap 2!")
            return redirect('guru_monitoring_pjbl')

    return render(request, 'dashboard/guru/orientasi.html', {
        'kelompok': kelompok,
        'pjbl': pjbl,  # 🔥 penting untuk template
        'anggota': kelompok.anggota.all(),  # 🔥 ini juga kamu salah sebelumnya
    })

@login_required
def guru_kelola_pjbl_global(request):
    if request.user.role != 'guru':
        return redirect('siswa_dashboard')
        
    pjbl_data = ProyekPjBL.objects.first()

    if request.method == 'POST':
        # Ambil data dari name="soal" dan name="kunci" di template kamu
        isi_soal = request.POST.get('soal') 
        isi_kunci = request.POST.get('kunci') 
        
        # Update semua proyek sekaligus
        ProyekPjBL.objects.all().update(
            instruksi=isi_soal,
            kunci_jawaban=isi_kunci
        )
        
        messages.success(request, "Konfigurasi Proyek C++ berhasil diperbarui secara global!")
        return redirect('guru_monitoring_pjbl') 

    return render(request, 'dashboard/guru/kelola_pjbl.html', {
        'pjbl': pjbl_data
    })

@login_required
def guru_monitoring_detail(request, kelompok_id):
    if request.user.role != 'guru':
        return redirect('siswa_dashboard')

    # 1. Ambil kelompok secara spesifik
    kelompok = get_object_or_404(Kelompok, id=kelompok_id)
    
    # 2. Ambil data global PjBL (untuk kunci jawaban/instruksi umum jika butuh)
    pjbl, _ = ProyekPjBL.objects.get_or_create(tugas=kelompok.proyek)

    # 3. Ambil jawaban tahap 1-6 untuk monitoring
    jawaban_list = {
        t: JawabanProyek.objects.filter(kelompok=kelompok, tahap=t).first()
        for t in range(1, 7)
    }

    if request.method == 'POST':
        # ==========================================
        # 🔥 FIX: SIMPAN SKENARIO KE MODEL KELOMPOK
        # ==========================================
        if 'btn_simpan_skenario' in request.POST:
            skenario_input = request.POST.get('skenario', '').strip()

            if not skenario_input:
                messages.warning(request, "Skenario tidak boleh kosong!")
            else:
                # Simpan ke model KELOMPOK, bukan ProyekPjBL
                kelompok.skenario_masalah = skenario_input
                
                # Otomatis buka Tahap 1 jika sebelumnya masih Tahap 0/belum mulai
                if kelompok.tahap_sekarang == 0:
                    kelompok.tahap_sekarang = 1
                
                kelompok.save()
                messages.success(request, f"Skenario untuk {kelompok.nama_kelompok} berhasil disimpan!")

        # ==========================================
        # VALIDASI TAHAP
        # ==========================================
        elif 'validasi_tahap' in request.POST:
            tahap = int(request.POST.get('tahap'))
            
            jawaban = JawabanProyek.objects.filter(
                kelompok=kelompok, 
                tahap=tahap
            ).first()

            if not jawaban or not jawaban.teks_rumusan:
                messages.warning(request, "Siswa belum mengisi progres pada tahap ini!")
            elif kelompok.tahap_sekarang == tahap:
                kelompok.tahap_sekarang += 1
                kelompok.save()
                messages.success(request, f"Tahap {tahap} berhasil divalidasi!")

        return redirect('guru_monitoring_detail', kelompok_id=kelompok.id)

    return render(request, 'dashboard/guru/monitoring_detail.html', {
        'kelompok': kelompok,
        'pjbl': pjbl,
        'jawaban_list': jawaban_list,
    })

@login_required
def simpan_skenario(request, kelompok_id):
    kelompok = get_object_or_404(Kelompok, id=kelompok_id)

    if request.method == 'POST':
        skenario = request.POST.get('skenario') 

        kelompok.skenario_masalah = skenario
        kelompok.save()

        messages.success(request, 'Skenario berhasil disimpan')

    return redirect('monitoring_kelompok', kelompok_id=kelompok.id)

@login_required
def kirim_chat(request):
    if request.method == "POST":
        pesan = request.POST.get("pesan")
        kelompok_id = request.POST.get("kelompok_id")

        kelompok = Kelompok.objects.get(id=kelompok_id)

        DiskusiPjBL.objects.create(
            kelompok=kelompok,
            user=request.user,
            pesan=pesan,
            tahap=1
        )

        return JsonResponse({"status": "ok"})

@login_required
def guru_nilai_kelompok(request, kelompok_id):
    try:
        kelompok = Kelompok.objects.get(id=kelompok_id)
        nilai = request.POST.get('nilai_proyek')
        
        if nilai:
            kelompok.nilai_proyek_saat_ini = float(nilai) # Sesuaikan nama field modelmu
            kelompok.save()
            messages.success(request, f"Nilai untuk {kelompok.nama_kelompok} berhasil disimpan!")
    except Kelompok.DoesNotExist:
        messages.error(request, "Kelompok tidak ditemukan.")
    
    return redirect('guru_monitoring_pjbl')