"""
Account-related views.
"""

__all__ = (
    "UserLoginView",
    "UserLogoutView",
    "UserRegisterView",
    "UserProfileView",
    "UserPictureUploadView",
    "UserPictureDeleteView",
)

from typing import override

from django.conf import settings
from django.contrib import auth, messages

# NOTE: See https://docs.djangoproject.com/en/6.0/topics/auth/default/#module-django.contrib.auth.views
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from django.views.generic import CreateView, DetailView, FormView, TemplateView

from ..forms import UserProfilePictureForm, UserRegisterForm
from ..models import Collection as CollectionModel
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

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["collections"] = self.get_collections(self.object)
        return context

    def get_collections(self, user: UserModel):
        if not self.request.user.is_authenticated:
            return user.collections.filter(
                visibility=CollectionModel.VisibilityChoices.PUBLIC
            )
        # NOTE: We can simplify the query if the user is viewing their own profile.
        if self.request.user == user:
            return user.collections.all()
        return user.collections.filter(
            visibility=CollectionModel.VisibilityChoices.PUBLIC
        ) | (user.collections.all() & self.request.user.collections.all())


class UserPictureUploadView(UserPassesTestMixin, FormView):
    username_field = "username"
    username_kwarg = "username"
    context_object_name = "user"
    form_class = UserProfilePictureForm
    template_name = "main/user_profile_picture_form.html"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.user = get_object_or_404(
            UserModel, **{self.username_field: kwargs[self.username_kwarg]}
        )

    @override
    def test_func(self):
        return self.request.user == self.user

    @override
    def get_initial(self):
        initial = super().get_initial()
        initial["picture"] = self.user.picture
        return initial

    @override
    def form_valid(self, form: UserProfilePictureForm):
        self.user.set_picture(form.get_picture())
        return super().form_valid(form)

    @override
    def get_success_url(self):
        return self.user.get_absolute_url()

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context[self.context_object_name] = self.user
        return context


class UserPictureDeleteView(UserPassesTestMixin, TemplateView):
    username_field = "username"
    username_kwarg = "username"
    context_object_name = "user"
    form_class = UserProfilePictureForm
    template_name = "main/user_profile_picture_confirm_delete.html"

    @override
    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.user = get_object_or_404(
            UserModel, **{self.username_field: kwargs[self.username_kwarg]}
        )

    def post(self, request, *args, **kwargs):
        self.user.picture.delete()
        self.user.picture_thumbnail.delete()
        messages.success(request, gettext("Deleted profile picture."))
        return HttpResponseRedirect(self.user.get_absolute_url())

    @override
    def test_func(self):
        return self.request.user == self.user

    @override
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context[self.context_object_name] = self.user
        return context
