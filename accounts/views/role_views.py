from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

@login_required
def role_redirect(request):
    user = request.user
    if user.role == 'guru':
        return redirect('guru_dashboard')
    elif user.role == 'siswa':
        return redirect('siswa_dashboard')
    else:
        return redirect('home')