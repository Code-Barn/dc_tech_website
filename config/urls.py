"""
URL configuration for dc_tech project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path
from mozilla_django_oidc.views import OIDCLogoutView

from apps.core.auth_pkce import (
    PKCEOIDCAuthenticationCallbackView,
    PKCEOIDCAuthenticationRequestView,
)


def secure_admin_login_redirect(request):
    if not request.user.is_authenticated:
        return redirect("oidc_authentication_init")
    return admin.site.index(request)


admin.site.login = secure_admin_login_redirect


urlpatterns = [
    path("admin/", admin.site.urls),
    path("oidc/authenticate/",
         PKCEOIDCAuthenticationRequestView.as_view(),
         name="oidc_authentication_init"),
    path("oidc/callback/",
         PKCEOIDCAuthenticationCallbackView.as_view(),
         name="oidc_authentication_callback"),
    path("oidc/logout/",
         OIDCLogoutView.as_view(),
         name="oidc_logout"),
    path("", include("core.urls")),
]
