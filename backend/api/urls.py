from django.urls import path, include

urlpatterns = [
    path('v1/', include([
        path('auth/', include('users.urls')),
        path('doctors/', include('doctors.urls')),
        path('patients/', include('patients.urls')),
        path('availability/', include('availability.urls')),
        path('bookings/', include('bookings.urls')),
    ])),
]
