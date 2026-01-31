from django.urls import path

from apps.views import DistrictListAPIView

urlpatterns = [
    path('districts/', DistrictListAPIView.as_view()),

]
