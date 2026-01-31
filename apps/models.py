from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator, FileExtensionValidator
from django.db import models
from django.db.models import CharField, ForeignKey, CASCADE
from django.utils.text import slugify
from mptt.models import MPTTModel, TreeForeignKey

uz_phone_validator = RegexValidator(
    regex=r'^(\+998|998)?[0-9]{9}$',
    message="Telefon raqam +998901234567 formatida bo‘lishi kerak"
)


def upload_image_size_5mb_validator(obj):
    if obj.size > 5 * 1024 * 1024:
        raise ValidationError('Rasm hajmi 5MB dan oshmasligi kerak')


from django.db import models
from django.utils.text import slugify


class SlugBaseModel(models.Model):
    slug = models.SlugField(max_length=255, unique=True, editable=False, blank=True)

    class Meta:
        abstract = True

    def _source_value(self) -> str:
        if hasattr(self, "name") and self.name:
            return self.name
        if hasattr(self, "title") and getattr(self, "title"):
            return getattr(self, "title")
        return ""

    def _unique_slug(self) -> str:
        base = slugify(self._source_value())
        if not base:
            return ""

        slug = base
        i = 1
        Model = self.__class__

        while Model.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            i += 1
            slug = f"{base}-{i}"

        return slug

    def save(self, *args, **kwargs):
        field = "name" if hasattr(self, "name") else ("title" if hasattr(self, "title") else None)

        if not self.pk:
            if not self.slug:
                self.slug = self._unique_slug()

        elif field:
            old_value = self.__class__.objects.filter(pk=self.pk).values_list(field, flat=True).first()
            new_value = getattr(self, field, "")

            if (old_value or "") != (new_value or ""):
                self.slug = self._unique_slug()

        super().save(*args, **kwargs)

class ImageBaseModel(models.Model):
    image = models.ImageField(
        upload_to='images/%Y/%m/%d',
        null=True, blank=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), upload_image_size_5mb_validator]
    )

    class Meta:
        abstract = True


class CreatedBaseModel(models.Model):
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class User(AbstractUser):
    class Type(models.TextChoices):
        ADMIN = 'admin', 'Admin'
        USER = 'user', 'User'
        SELLER = 'seller', 'Seller'
        MANAGER = 'manager', 'Manager'

    phone = models.CharField(max_length=15, validators=[uz_phone_validator], unique=True)
    type = models.CharField(max_length=25, choices=Type.choices, default=Type.USER)
    birth_date = models.DateField(null=True, blank=True)
    username = None
    USERNAME_FIELD = 'phone'


class Category(SlugBaseModel, ImageBaseModel, MPTTModel):
    name = models.CharField(max_length=255)
    parent = TreeForeignKey('self', models.CASCADE, null=True, blank=True, related_name='children')

    def __str__(self):
        return self.name


class Seller(models.Model):
    name = models.CharField(max_length=255)
    owner = models.ForeignKey('apps.User', models.CASCADE, related_name='sellers')


class Product(SlugBaseModel, CreatedBaseModel):
    name = models.CharField(max_length=255)
    price = models.PositiveIntegerField()
    discount = models.PositiveSmallIntegerField(default=0)
    quantity = models.PositiveIntegerField(default=0)  # Ombordagi soni
    description = models.TextField(blank=True)
    seller = models.ForeignKey('apps.Seller', models.CASCADE, related_name='products')
    category = models.ForeignKey('apps.Category', models.CASCADE, related_name='products')


class ProductImage(ImageBaseModel):
    product = models.ForeignKey('apps.Product', models.CASCADE, related_name='images')


class Cart(models.Model):
    user = models.OneToOneField('apps.User', models.CASCADE, related_name='cart')


class CartItem(models.Model):
    cart = models.ForeignKey('apps.Cart', models.CASCADE, related_name='items')
    product = models.ForeignKey('apps.Product', models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)


class Favorite(models.Model):
    user = models.ForeignKey('apps.User', models.CASCADE, related_name='favorites')
    product = models.ForeignKey('apps.Product', models.CASCADE, related_name='favored_by')


class Region(models.Model):
    name = CharField(max_length=255)


class Districts(models.Model):
    name = CharField(max_length=255)
    region = ForeignKey('apps.Region', CASCADE, related_name='districts')
