from rest_framework.authentication import SessionAuthentication

class CsrfExemptSessionAuthentication(SessionAuthentication):
    """
    Custom SessionAuthentication that skips CSRF checks.
    Useful for login/register entry points in decoupled frontends.
    """
    def enforce_csrf(self, request):
        return  # To not perform the csrf check previously happening
