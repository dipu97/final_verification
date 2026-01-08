import csv
from django.contrib import admin
from .models import Product, ProductUnit, VerificationLog, Category,ProductImage
import zipfile
from django.http import HttpResponse
from io import BytesIO
from django.core.files.storage import default_storage
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
@admin.action(description="Unblock selected products")
def unblock_selected(modeladmin, request, queryset):
    updated = queryset.update(is_blocked=False, verification_attempts=0)
    modeladmin.message_user(request, f"{updated} product(s) unblocked and reset.")

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name',  'stock_count','price']
    actions = ['download_qr_csv', 'download_qr_zip','download_certificate_zip']

    def download_qr_csv(self, request, queryset):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="qr_codes.csv"'
        writer = csv.writer(response)
        writer.writerow(['Product', 'Serial Number', 'SKU', 'QR Code URL','URL', 'QR Code Image URL'])

        for product in queryset:
            for unit in product.units.all():
                qr_url = unit.qr_code.url if unit.qr_code else ''
                qr_image_url = f"https://yourdomain.com{qr_url}" if qr_url else ''
                writer.writerow([product.name, unit.serial_number, unit.sku, qr_url,unit.url, qr_image_url])
        return response

    def download_qr_zip(self, request, queryset):
        buffer = BytesIO()
        with zipfile.ZipFile(buffer, 'w') as zip_file:
            for product in queryset:
                for unit in product.units.all():
                    if unit.qr_code:
                        path = unit.qr_code.name
                        with default_storage.open(path, 'rb') as f:
                            zip_file.writestr(f'{unit.serial_number}.png', f.read())
        buffer.seek(0)
        response = HttpResponse(buffer.read(), content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename="qr_codes.zip"'
        return response
    def download_certificates_zip(self, request, queryset):
        if not queryset.exists():
            self.message_user(request, "No units selected.")
            return

        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
            for unit in queryset:
                pdf_content = unit.generate_pdf_certificate()
                filename = f"certificate_{unit.serial_number}.pdf"
                zip_file.writestr(filename, pdf_content)

        zip_buffer.seek(0)
        response = HttpResponse(zip_buffer, content_type='application/zip')
        response['Content-Disposition'] = 'attachment; filename=certificates.zip'
        return response



    download_qr_csv.short_description = "Download QR Codes as CSV"
    download_qr_zip.short_description = "Download QR Codes as ZIP"
    download_certificates_zip.short_description = "Download certificates as ZIP"

@admin.register(ProductUnit)
class ProductUnitAdmin(admin.ModelAdmin):
    list_display = ('serial_number', 'sku', 'verification_attempts', 'is_blocked','product')
    list_filter = ('is_blocked',)
    search_fields = ('serial_number', 'sku')
    actions = [unblock_selected]
admin.site.register(VerificationLog)
@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ('id','product', 'images')
    list_filter = ('product', 'images')
    search_fields = ('product', 'images')