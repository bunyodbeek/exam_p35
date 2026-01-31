from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.generics import ListAPIView, CreateAPIView

from apps.models import Districts
from apps.serializers import DistrictModelSerializer


class DistrictListAPIView(ListAPIView):
    queryset = Districts.objects.all()
    serializer_class = DistrictModelSerializer
    filter_backends = DjangoFilterBackend,
    filterset_fields = 'region_id',
    pagination_class = None
