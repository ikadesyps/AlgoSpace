from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
# Sesuaikan dengan nama fungsi yang ada di file redirect kamu
# Jika tadi kamu sudah ganti nama file jadi role_views, sesuaikan importnya
from accounts.views.role_views import role_redirect 
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Authentication
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Redirect setelah login (Akses utama di root '')
    path('', role_redirect, name='post_login'),

    # Sertakan URL dari app accounts (untuk guru, siswa, dll)
    path('accounts/', include('accounts.urls')), 
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)