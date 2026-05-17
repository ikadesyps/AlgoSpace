from django.shortcuts import redirect

def home(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.role == 'guru':
        return redirect('guru_dashboard')
    elif request.user.role == 'siswa':
        return redirect('siswa_dashboard')

    return redirect('/admin/')
