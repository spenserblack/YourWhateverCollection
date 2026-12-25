"""
Account-related views.
"""

__all__ = ("UserLoginView", "UserLogoutView", "UserRegisterView", "UserProfileView")

from typing import override

from django.conf import settings
from django.contrib import auth

# NOTE: See https://docs.djangoproject.com/en/6.0/topics/auth/default/#module-django.contrib.auth.views
from django.contrib.auth import views as auth_views
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DetailView

from ..forms import UserRegisterForm
from ..models import User as UserModel


class UserLoginView(auth_views.LoginView):
    template_name = "main/user_login_form.html"


class UserLogoutView(auth_views.LogoutView):
    pass


class UserRegisterView(SuccessMessageMixin, CreateView):
    model = UserModel
    form_class = UserRegisterForm
    template_name_suffix = "_register_form"
    success_url = reverse_lazy("main:index")
    success_message = _("%(username)s created and logged in.")

    @override
    def get_form(self, form_class=None):
        # NOTE: Cache the form instance to be used in other methods.
        self._form: UserRegisterForm = super().get_form(form_class)
        return self._form

    @override
    def get_initial(self):
        initial = super().get_initial()
        if (next_url := self.request.GET.get("next")) is not None:
            initial["next"] = next_url
        return initial

    @override
    def form_valid(self, form):
        response = super().form_valid(form)
        auth.login(self.request, form.instance)
        return response

    @override
    def get_success_url(self):
        return self._form.get_success_url() or super().get_success_url()


class UserProfileView(DetailView):
    """
    User detail view. If the username is not in the URL, then the user's profile is
    shown.
    """

    model = UserModel
    template_name_suffix = "_profile"
    context_object_name = "user"
    username_field = "username"
    username_kwarg = "username"
    login_url = settings.LOGIN_URL

    @override
    def dispatch(self, request, *args, **kwargs):
        if self.username_kwarg not in kwargs and not request.user.is_authenticated:
            return HttpResponseRedirect(self.login_url)
        return super().dispatch(request, *args, **kwargs)

    @override
    def get_object(self, queryset=None):
        username: str | None = self.kwargs.get(self.username_kwarg)
        if username is None:
            return self.request.user
        if queryset is None:
            queryset = self.get_queryset()
        return get_object_or_404(queryset, **{self.username_field: username})
