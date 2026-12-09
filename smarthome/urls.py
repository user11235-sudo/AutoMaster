from django.contrib import admin
from django.urls import include, path
from rest_framework import routers

from devices.views import DeviceViewSet
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)


# Маршрутизатор устройств
device_router = routers.SimpleRouter()

device_router.register(
    r'devices',
    DeviceViewSet,
    basename='device'
)


urlpatterns = [
    # OpenAPI schema
path(
    'api/schema/',
    SpectacularAPIView.as_view(),
    name='schema'
),

# Swagger UI
path(
    'api/docs/',
    SpectacularSwaggerView.as_view(url_name='schema'),
    name='swagger-ui'
),

# ReDoc
path(
    'api/redoc/',
    SpectacularRedocView.as_view(url_name='schema'),
    name='redoc'
),
    path('admin/', admin.site.urls),

    # API приложения workshop_app
    path('api/', include('workshop_app.urls')),

    # API устройств
    path('api/', include(device_router.urls)),

    # Авторизация Django REST Framework
    path(
        'api-auth/',
        include('rest_framework.urls', namespace='rest_framework')
    ),
]