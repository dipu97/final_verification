import uuid
import segno
from io import BytesIO
from django.core.files import File
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()
class Category(models.Model):
    id=models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    def __str__(self):
        return self.name
class Product(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=255)
    brand=models.CharField(max_length=255)
    description = models.TextField(blank=True)
    stock_count = models.PositiveIntegerField(default=0)
    price = models.PositiveIntegerField(default=0)
    units_sold = models.PositiveIntegerField(default=0,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    TYPE_CHOICES = [
        ('Synthetic', 'Synthetic'),
        ('Mineral', 'Mineral'),
        ('Semi-synthetic', 'Semi-synthetic'),
    ]
    type = models.CharField(max_length=20, choices=TYPE_CHOICES,null=True, blank=True,help_text='Type of product')
    GRADE_CHOICES = [
        ("20W50", "20W50"),
        ("10W30", "10W30"),
        ("10W40", "10W40"),
        ("20W40", "20W40"),
        ("HD40", "HD40"),
        ("HD50", "HD50"),
    ]

    grade = models.CharField(
        max_length=10,
        choices=GRADE_CHOICES,
        blank=True,
        null=True,  # Optional: allows NULL in DB if grade not set
        help_text="Select product grade"
    )
    def __str__(self):
        return self.name
class ProductImage(models.Model):
    id=models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    images = models.ImageField(upload_to='product_images/')
    alt_text = models.CharField(max_length=255, blank=True)
class ProductUnit(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="units")
    serial_number = models.CharField(max_length=100, unique=True)
    sku = models.CharField(max_length=100)
    is_registered = models.BooleanField(default=False)
    url=models.URLField(blank=True)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True)
    is_blocked = models.BooleanField(default=False)

    verification_attempts = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.serial_number:
            self.serial_number = f"SN-{uuid.uuid4().hex[:12].upper()}"
        if not self.sku:
            self.sku=f"SKU-{uuid.uuid4().hex[:10].upper()}"

        if not self.qr_code:
            verify_url = f"https://rreb.optimapro.net/verify/?code={self.serial_number}/"
            qr_img = segno.make(verify_url)

            buffer = BytesIO()
            qr_img.save(buffer, kind='png')  # ✅ use kind='png' instead of format='PNG'
            buffer.seek(0)

            self.qr_code.save(f'{self.serial_number}.png', File(buffer), save=True)
        if not self.url:
            self.url = f"https://rre.optimapro.net/verify/?code={self.serial_number}/"


        super().save(*args, **kwargs)

    def __str__(self):
        return self.serial_number

class VerificationLog(models.Model):
    product_unit = models.ForeignKey(ProductUnit, on_delete=models.CASCADE, related_name="logs")
    ip_address = models.GenericIPAddressField()
    timestamp = models.DateTimeField(auto_now_add=True)
    result = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.product_unit.serial_number} - {self.result} at {self.timestamp}"


