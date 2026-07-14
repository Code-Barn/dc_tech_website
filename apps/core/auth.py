import environ

from mozilla_django_oidc.auth import OIDCAuthenticationBackend

env = environ.Env()


class MyOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    def get_username(self, claims):
        return claims.get("sub")

    def filter_users_by_claims(self, claims):
        did = claims.get("sub")
        if not did:
            return self.UserModel.objects.none()
        return self.UserModel.objects.filter(username=did)

    def create_user(self, claims):
        user = super().create_user(claims)
        user.email = claims.get("email", "")
        user.set_unusable_password()
        return self._evaluate_admin_elevation(user)

    def update_user(self, user, claims):
        user.email = claims.get("email", "")
        return self._evaluate_admin_elevation(user)

    def _evaluate_admin_elevation(self, user):
        if not user or user.is_anonymous:
            return user
        master_admin_did = env.str("ADMIN_DID", default="")
        if master_admin_did and user.username == master_admin_did:
            user.is_staff = True
            user.is_superuser = True
        user.save()
        return user
