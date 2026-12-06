from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST


class ArchiveLoginView(LoginView):
    template_name = "private_archive/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("private_archive:dashboard")


@login_required
@require_POST
def archive_logout(request):
    logout(request)
    return redirect("private_archive:login")
