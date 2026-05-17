from django import forms
from .models import Tugas, PengumpulanTugas, Materi, Quiz, Pertanyaan

class TugasForm(forms.ModelForm):
    class Meta:
        model = Tugas
        fields = ['topik', 'judul', 'file_soal', 'deskripsi', 'deadline']
        widgets = {
            'judul': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'deskripsi': forms.Textarea(attrs={'rows': 4, 'class': 'w-full p-2 border rounded-lg'}),
            'topik': forms.Select(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'deadline': forms.DateTimeInput(attrs={
                'type': 'datetime-local', 
                'class': 'w-full p-2 border rounded-lg'
            }),
            'file_soal': forms.FileInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
        }

class PengumpulanTugasForm(forms.ModelForm):
    class Meta:
        model = PengumpulanTugas
        fields = ['file_jawaban', 'catatan_siswa']
        widgets = {
            'catatan_siswa': forms.Textarea(attrs={'rows': 3, 'class': 'w-full p-2 border rounded-lg', 'placeholder': 'Tambah catatan (opsional)...'}),
            'file_jawaban': forms.FileInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
        }

class MateriForm(forms.ModelForm):
    class Meta:
        model = Materi
        # Field di bawah ini disesuaikan dengan models.py kamu
        fields = ['topik', 'judul', 'konten_teks', 'file_pendukung', 'video_url']
        widgets = {
            'topik': forms.Select(attrs={'class': 'w-full p-3 rounded-xl border border-slate-200'}),
            'judul': forms.TextInput(attrs={'class': 'w-full p-3 rounded-xl border border-slate-200', 'placeholder': 'Judul materi'}),
            'konten_teks': forms.Textarea(attrs={'class': 'w-full p-3 rounded-xl border border-slate-200', 'rows': 5, 'placeholder': 'Penjelasan materi...'}),
            'file_pendukung': forms.FileInput(attrs={'class': 'w-full p-2 text-sm text-slate-500'}),
            'video_url': forms.URLInput(attrs={'class': 'w-full p-3 rounded-xl border border-slate-200', 'placeholder': 'URL Video (opsional)'}),
        }

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['topik', 'judul', 'jenis', 'is_active', 'instruksi']
        widgets = {
            'topik': forms.Select(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'judul': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg', 'placeholder': 'Contoh: Pre-test Logika'}),
            'tipe': forms.Select(attrs={'class': 'w-full p-2 border rounded-lg'}),
        }

class PertanyaanForm(forms.ModelForm):
    class Meta:
        model = Pertanyaan
        fields = ['teks_pertanyaan', 'opsi_a', 'opsi_b', 'opsi_c', 'opsi_d', 'opsi_e', 'jawaban_benar']
        widgets = {
            'teks_pertanyaan': forms.Textarea(attrs={'class': 'w-full p-2 border rounded-lg', 'rows': 2}),
            'opsi_a': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'opsi_b': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'opsi_c': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'opsi_d': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'opsi_e': forms.TextInput(attrs={'class': 'w-full p-2 border rounded-lg'}),
            'jawaban_benar': forms.Select(attrs={'class': 'w-full p-2 border rounded-lg'}),
        }