from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from shared.responses import success_response

@api_view(['GET'])
@permission_classes([AllowAny])
def api_root_view(request):
    """
    Landing view for the root URL, confirming the API is active.
    """
    return success_response(
        message="Mini Hospital Management System (HMS) API is online.",
        data={
            "version": "v1",
            "documentation": "/api/v1/",
            "admin": "/admin/"
        }
    )
