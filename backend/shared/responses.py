from rest_framework.response import Response
from rest_framework import status

def success_response(data=None, message="Success", status_code=status.HTTP_200_OK):
    """
    Standardized success response format:
    { "success": true, "data": { ... }, "message": "Success message" }
    """
    return Response({
        "success": True,
        "data": data,
        "message": message
    }, status=status_code)

def error_response(message="Error occurred", data=None, status_code=status.HTTP_400_BAD_REQUEST):
    """
    Standardized error response format. If data (errors) is provided, 
    it attempts to pre-format a helpful summary message.
    """
    if data and isinstance(data, dict):
        # Extract first error message for a better summary message
        first_field = next(iter(data))
        first_error = data[first_field]
        if isinstance(first_error, list):
            first_error = first_error[0]
        message = f"{first_field.capitalize()}: {first_error}"

    return Response({
        "success": False,
        "data": data,
        "message": message
    }, status=status_code)
