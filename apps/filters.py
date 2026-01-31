from django_filters import FilterSet, NumberFilter

from .models import Districts


class DistrictFilter(FilterSet):
    region_id = NumberFilter(field_name="region_id")

    class Meta:
        model = Districts
        fields = ["region_id"]