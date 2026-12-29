from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import RegisterForm, EmailAuthenticationForm

# Uncomment after uncommenting EmailAuthenticationForm in accounts/forms.py:
# from .forms import EmailAuthenticationForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect("core:myindex")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. Welcome to Nexaprime.")

            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and url_has_allowed_host_and_scheme(
                url=next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)

            return redirect("core:myindex")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


# --- Enable once EmailAuthenticationForm is uncommented in accounts/forms.py ---
class CustomLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "accounts/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("core:myindex")

    def form_valid(self, form):
        messages.success(self, "Signed in successfully.")
        return super().form_valid(form)


login_view = CustomLoginView.as_view()


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("accounts:login")
