from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers

from lab3 import settings
from main_project.views import *
from main_project import views

router = routers.DefaultRouter()

router.register(r'vehicle_employee', Vehicle_employeeViewSet, basename='vehicle_employee')
router.register(r'vehicles', VehicleViewSet, basename='vehicle')
router.register(r'races', RaceViewSet, basename='race')
router.register(r'routes', RouteViewSet, basename='route')
router.register(r'companies', CompanyViewSet, basename='company')
router.register('employees', EmployeeViewSet, basename='employee')
router.register('directors', DirectorViewSet, basename='director')
router.register('route_stop', Route_stopViewSet, basename='route_stop')
router.register('stops', StopViewSet, basename='stop')
router.register('tickets', TicketViewSet, basename='ticket')

urlpatterns = [
    path('api/', include(router.urls)),
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
    path("api/auth/", include("authentication.urls")),
    path('tickets-report/', TicketReportView.as_view(), name='ticket-report'),
    path('', include('webapp.urls')),
    path("dashboard/", views.dashboard),
    path('django_plotly_dash/', include('django_plotly_dash.urls')),
    path('bokeh_dashboard/', views.dashboard_view, name='dashboard'),
    path("parallel/", parallel_dashboard, name="parallel_dashboard"),
]


if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
