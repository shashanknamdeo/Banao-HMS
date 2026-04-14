import os
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from django.utils import timezone
from .models import User

# Allow insecure transport and relaxed scope for local development
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
os.environ['OAUTHLIB_RELAX_TOKEN_SCOPE'] = '1'


class GoogleAuthInitView(APIView):
    """
    Step 1: Redirect user to Google for authorization.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        flow = Flow.from_client_secrets_file(
            settings.GOOGLE_OAUTH_CLIENT_CONFIG,
            scopes=settings.GOOGLE_OAUTH_SCOPES,
            redirect_uri=settings.GOOGLE_OAUTH_CALLBACK_URL
        )

        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true',
            prompt='consent' # Force consent to ensure refresh token is provided
        )

        # Store state and code_verifier in session for PKCE validation
        request.session['google_oauth_state'] = state
        request.session['google_oauth_code_verifier'] = flow.code_verifier
        
        return redirect(authorization_url)


class GoogleAuthCallbackView(APIView):
    """
    Step 2: Handle Google's callback and save tokens.
    """
    permission_classes = [permissions.AllowAny] # Google redirects here

    def get(self, request):
        state = request.query_params.get('state')
        # In a real app, verify state against session
        # session_state = request.session.get('google_oauth_state')
        
        flow = Flow.from_client_secrets_file(
            settings.GOOGLE_OAUTH_CLIENT_CONFIG,
            scopes=settings.GOOGLE_OAUTH_SCOPES,
            redirect_uri=settings.GOOGLE_OAUTH_CALLBACK_URL
        )
        
        # Capture the full response URL and retrieve code_verifier
        authorization_response = request.build_absolute_uri()
        code_verifier = request.session.get('google_oauth_code_verifier')
        
        try:
            flow.fetch_token(
                authorization_response=authorization_response,
                code_verifier=code_verifier
            )
            credentials = flow.credentials

            
            # Fetch User Info to get Google Email
            user_info_service = build('oauth2', 'v2', credentials=credentials)
            user_info = user_info_service.userinfo().get().execute()
            google_email = user_info.get('email')

            if request.user.is_authenticated:
                user = request.user
            else:
                return Response({"error": "User not authenticated during callback"}, status=401)

            user.google_access_token = credentials.token
            user.google_refresh_token = credentials.refresh_token
            
            # Make expiry aware if it's naive to avoid Django warnings
            expiry = credentials.expiry
            if expiry and timezone.is_naive(expiry):
                expiry = timezone.make_aware(expiry)
            user.google_token_expiry = expiry
            
            user.google_email = google_email
            user.google_connected = True
            user.save()



            # Redirect back to frontend dashboard
            return redirect('http://localhost:5173/dashboard?google=connected')
        
        except Exception as e:
            print(f"Callback error: {e}")
            return redirect('http://localhost:5173/dashboard?google=error')
