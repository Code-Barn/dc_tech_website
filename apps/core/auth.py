"""
Custom OIDC authentication backend — PKCE-only, no client_secret.

Conforms to the 5 Uncompromising Rules of Ingress Federation:
  Rule 2: Inherits auth.Backend, NOT OIDCAuthenticationBackend
  Rule 4: Username anchored to 'sub' claim DID string
  §6.2:   Sovereign Admin Posture Hook (elevation-only, dirty-flag)

Reference: docs/ecosystem_shared/OMNI_SOCIAL_AUTH_STANDARDIZATION.md
"""

import logging

import requests
from django.conf import settings
from django.contrib.auth.backends import BaseBackend
from django.urls import reverse
from mozilla_django_oidc.utils import absolutify

logger = logging.getLogger(__name__)


def evaluate_sovereign_admin_posture(user):
    """AUTH_FLOW_SPECIFICATION.md §6.2 — Canonical admin elevation.

    Idempotent, elevation-only. Compares user.username against
    settings.ADMIN_DID and grants staff/superuser if matched.
    """
    target_admin_did = getattr(settings, "ADMIN_DID", None)
    if not target_admin_did:
        return user

    if user.username == target_admin_did:
        dirty = False
        if not user.is_staff:
            user.is_staff = True
            dirty = True
        if not user.is_superuser:
            user.is_superuser = True
            dirty = True
        if user.has_usable_password():
            user.set_unusable_password()
            dirty = True
        if dirty:
            user.save(update_fields=["is_staff", "is_superuser", "password"])

    return user


class PKCEAuthenticationBackend(BaseBackend):
    """Rule 2 + Rule 4 + §6.2: Public client, DID lookup, Sovereign Posture.

    Inherits from django.contrib.auth.Backend to avoid any pre-shared
    credential checks or OIDC_RP_CLIENT_SECRET enforcement that
    OIDCAuthenticationBackend would impose at __init__ time.

    The code verifier proves possession of the original challenge and
    replaces the static shared secret for public clients (RFC 7636).
    """

    def authenticate(self, request, code_verifier=None, nonce=None, **kwargs):
        """Execute the PKCE token exchange and return the authenticated
        user, or None on any failure.

        Instance-caches code_verifier to survive internal method transitions.
        """
        if code_verifier is not None:
            self.pkce_code_verifier = code_verifier

        if not request:
            return None

        code = request.GET.get("code")
        state = request.GET.get("state")

        if not (code and state):
            return None

        token_payload = {
            "client_id": self._get_setting("OIDC_RP_CLIENT_ID"),
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": absolutify(
                request,
                reverse(
                    self._get_setting(
                        "OIDC_AUTHENTICATION_CALLBACK_URL",
                        "oidc_authentication_callback",
                    )
                ),
            ),
        }

        code_verifier = getattr(self, "pkce_code_verifier", None)
        if code_verifier is not None:
            token_payload["code_verifier"] = code_verifier

        try:
            token_info = self._do_token_request(token_payload)
        except requests.ConnectionError:
            logger.error("Connection refused by token endpoint")
            return None
        except requests.Timeout:
            logger.error("Token endpoint timed out")
            return None
        except requests.RequestException as exc:
            logger.error("Token exchange failed: %s", exc)
            return None

        if "error" in token_info:
            logger.warning(
                "Token error [%s]: %s",
                token_info.get("error"),
                token_info.get("error_description", "(no description)"),
            )
            return None

        try:
            user_info = self._do_userinfo_request(token_info)
        except requests.ConnectionError:
            logger.error("Connection refused by userinfo endpoint")
            return None
        except requests.Timeout:
            logger.error("UserInfo endpoint timed out")
            return None
        except requests.RequestException as exc:
            logger.error("UserInfo request failed: %s", exc)
            return None

        return self._get_or_create_user(user_info)

    def get_user(self, user_id):
        """Required by Django's auth framework."""
        from django.contrib.auth import get_user_model

        User = get_user_model()
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None

    # ------------------------------------------------------------------
    # Back-channel HTTP helpers
    # ------------------------------------------------------------------

    def _do_token_request(self, payload: dict) -> dict:
        """POST to the OP's token endpoint."""
        response = requests.post(
            self._get_setting("OIDC_OP_TOKEN_ENDPOINT"),
            data=payload,
            verify=self._get_setting("OIDC_VERIFY_SSL", True),
            timeout=self._get_setting("OIDC_TIMEOUT", 10),
        )
        response.raise_for_status()
        return response.json()

    def _do_userinfo_request(self, token_info: dict) -> dict:
        """GET the user profile from the OP's userinfo endpoint."""
        access_token = token_info.get("access_token")
        if not access_token:
            raise ValueError("Token response missing access_token")

        response = requests.get(
            self._get_setting("OIDC_OP_USER_ENDPOINT"),
            headers={"Authorization": f"Bearer {access_token}"},
            verify=self._get_setting("OIDC_VERIFY_SSL", True),
            timeout=self._get_setting("OIDC_TIMEOUT", 10),
        )
        response.raise_for_status()
        return response.json()

    # ------------------------------------------------------------------
    # User provisioning — DID-only lookup, no email fallback
    # ------------------------------------------------------------------

    def _get_or_create_user(self, user_info: dict):
        """Rule 4: username = sub. §6.2: Sovereign Admin Posture."""
        from django.contrib.auth import get_user_model

        User = get_user_model()

        sub = user_info.get("sub")
        if not sub:
            logger.warning("OIDC userinfo missing 'sub' claim")
            return None

        username = sub

        try:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "email": user_info.get("email", ""),
                    "first_name": user_info.get("given_name", ""),
                    "last_name": user_info.get("family_name", ""),
                },
            )
        except Exception:
            logger.exception("User provisioning failed for %s", username)
            return None

        evaluate_sovereign_admin_posture(user)

        return user

    # ------------------------------------------------------------------
    # Settings helper
    # ------------------------------------------------------------------

    @staticmethod
    def _get_setting(key: str, default=None):
        """Read a Django setting with a safe fallback."""
        return getattr(settings, key, default)
