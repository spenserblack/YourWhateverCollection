"""
Account-related views.
"""

__all__ = ("UserLoginView", "UserLogoutView")

# NOTE: See https://docs.djangoproject.com/en/6.0/topics/auth/default/#module-django.contrib.auth.views
from django.contrib.auth import views as auth_views


class UserLoginView(auth_views.LoginView):
    template_name = "main/account_login.html"


class UserLogoutView(auth_views.LogoutView):
    pass
