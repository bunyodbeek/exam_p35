from rest_framework.serializers import ModelSerializer

from apps.models import Districts


class DistrictModelSerializer(ModelSerializer):
    class Meta:
        model = Districts
        fields = ["id", "name", "region"]


from rest_framework.exceptions import ValidationError
from apps.models import CartItem


class CartItemModelSerializer(ModelSerializer):
    class Meta:
        model = CartItem
        fields = ["id", "user", "product", "quantity", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        product = attrs.get("product")
        qty = attrs.get("quantity")

        if qty <= 0:
            raise ValidationError({"quantity": "Miqdor 1 dan katta bo‘lishi kerak"})

        if product.quantity < qty:
            raise ValidationError({"detail": "Omborda mahsulot yetarli emas"})

        return attrs
