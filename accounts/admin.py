from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
# Tambahkan Kelas dan Siswa di baris import ini
from .models import Topik, Materi, Tugas, PengumpulanTugas, Kelompok, Kelas, Siswa, Quiz

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active')
    search_fields = ('username',)
    ordering = ('username',)

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Role', {'fields': ('role',)}),
        ('Status', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username',
                'role',
                'password1',
                'password2',
                'is_active',
                'is_staff',
            ),
        }),
    )

# --- Register Model Baru ---
@admin.register(Kelas)
class KelasAdmin(admin.ModelAdmin):
    list_display = ('nama_kelas', 'jurusan', 'tingkat')
    search_fields = ('nama_kelas', 'jurusan')

@admin.register(Siswa)
class SiswaAdmin(admin.ModelAdmin):
    list_display = ('nis', 'user', 'kelas', 'jenis_kelamin')
    list_filter = ('kelas', 'jenis_kelamin')
    search_fields = ('nis', 'user__username')

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('judul', 'jenis', 'kelas', 'topik', 'is_active')
    list_filter = ('jenis', 'kelas', 'topik')



# --- Register Model Lainnya ---
admin.site.register(Tugas)
admin.site.register(Topik)
admin.site.register(Materi)
admin.site.register(PengumpulanTugas)
admin.site.register(Kelompok)