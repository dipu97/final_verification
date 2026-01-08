# # products/serializers.py
# from rest_framework import serializers
# from .models import Category, Product, ProductUnit,ProductImage
# class ProductImageSerializer(serializers.ModelSerializer):
#     images = serializers.SerializerMethodField()
#
#     def get_images(self, obj):
#         request = self.context.get('request')
#         if request:
#             return request.build_absolute_uri(obj.images.url)
#         return obj.images.url
#
#     class Meta:
#         model = ProductImage
#         fields = ['id', 'images', 'alt_text']
# class CategorySerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Category
#         fields = ['id', 'name']
#
# class ProductUnitSerializer(serializers.ModelSerializer):
#     product=serializers.PrimaryKeyRelatedField(queryset=Product.objects.all())
#     class Meta:
#         model = ProductUnit
#         fields = [
#             'id', 'serial_number', 'sku', 'is_registered', 'url', 'qr_code',
#             'is_blocked', 'verification_attempts','product'
#         ]
# class ProductSerializer(serializers.ModelSerializer):
#     images = ProductImageSerializer(source='productimage_set', many=True, read_only=True)
#     category = CategorySerializer(read_only=True)
#     id = serializers.PrimaryKeyRelatedField(
#         queryset=Category.objects.all(), source='category', write_only=True
#     )
#     units = ProductUnitSerializer(many=True, read_only=True)
#
#     class Meta:
#         model = Product
#         fields = ['id', 'name', 'category', 'description', 'price', 'stock_count', 'type', 'grade', 'units_sold','units','images','brand']
#
from rest_framework import serializers
from .models import Category, Product, ProductImage, ProductUnit, VerificationLog


# 1️⃣ Category Serializer
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


# 2️⃣ Product Image Serializer
class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'images', 'alt_text']


# 3️⃣ Product Unit Serializer (for verification/QR tracking)
class ProductUnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductUnit
        fields = [
            'id',
            'serial_number',
            'sku',
            'is_registered',
            'url',
            'qr_code',
            'is_blocked',
            'verification_attempts'
        ]


# 4️⃣ Product Serializer (main)
class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    images = serializers.SerializerMethodField()
    units = ProductUnitSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'name',
            'brand',
            'description',
            'price',
            'stock_count',
            'units_sold',
            'type',
            'grade',
            'category',
            'images',
            'units'
        ]

    def get_images(self, obj):
        """
        Returns all image URLs for a product.
        """
        images = ProductImage.objects.filter(product=obj)
        return ProductImageSerializer(images, many=True, context=self.context).data


# 5️⃣ Verification Log Serializer (optional, for verify history API)
class VerificationLogSerializer(serializers.ModelSerializer):
    product_unit = serializers.StringRelatedField()

    class Meta:
        model = VerificationLog
        fields = ['id', 'product_unit', 'ip_address', 'timestamp', 'result']
