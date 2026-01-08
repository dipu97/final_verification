
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']



class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'images', 'alt_text']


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


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)  # <-- no SerializerMethodField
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

# class ProductSerializer(serializers.ModelSerializer):
#     category = CategorySerializer(read_only=True)
#     images = serializers.SerializerMethodField()
#     units = ProductUnitSerializer(many=True, read_only=True)
#
#     class Meta:
#         model = Product
#         fields = [
#             'id',
#             'name',
#             'brand',
#             'description',
#             'price',
#             'stock_count',
#             'units_sold',
#             'type',
#             'grade',
#             'category',
#             'images',
#             'units'
#         ]
#
#     def get_images(self, obj):
#         """
#         Returns all image URLs for a product.
#         """
#         images = ProductImage.objects.filter(product=obj)
#         return ProductImageSerializer(images, many=True, context=self.context).data


# 5️⃣ Verification Log Serializer (optional, for verify history API)
class VerificationLogSerializer(serializers.ModelSerializer):
    product_unit = serializers.StringRelatedField()

    class Meta:
        model = VerificationLog
        fields = ['id', 'product_unit', 'ip_address', 'timestamp', 'result']
