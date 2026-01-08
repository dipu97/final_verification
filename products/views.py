
from rest_framework import generics
from .models import Category, ProductUnit,VerificationLog
from .serializers import CategorySerializer, ProductSerializer
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from .models import Product

from .pagination import LargeResultsSetPagination  

class ProductListView(ListAPIView):
    queryset = Product.objects.all().order_by('-created_at')
    serializer_class = ProductSerializer
    pagination_class = LargeResultsSetPagination


class ProductDetailView(RetrieveAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    lookup_field = 'id'

class ProductSearchView(APIView):
    """
    Universal search by name, brand, or grade.
    Example: /api/products/search/?q=toyota
    """

    def get(self, request):
        query = request.GET.get('q', '').strip()
        if not query:
            return Response(
                {"detail": "Please provide a search query (?q=...)."},
                status=status.HTTP_400_BAD_REQUEST
            )

        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(brand__icontains=query) |
            Q(grade__icontains=query)
        ).distinct()

        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


# 4️⃣ Homepage View
class HomepageDataView(APIView):
    """
    Returns latest products for homepage.
    Example: /api/products/home/
    """

    def get(self, request):
        latest_products = Product.objects.order_by('-created_at')[:10]
        data = {
            "latest": ProductSerializer(latest_products, many=True).data
        }
        return Response(data, status=status.HTTP_200_OK)


# 5️⃣ Contact Form View
class ContactView(APIView):
    """
    Handles contact form submission.
    Sends email to admin and confirmation to customer.
    Example: POST /api/contact/
    """

    def post(self, request):
        name = request.data.get('name')
        email = request.data.get('email')
        message = request.data.get('message')

        if not all([name, email, message]):
            return Response(
                {"detail": "Name, email, and message are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        admin_email = getattr(settings, 'ADMIN_EMAIL', None)
        if not admin_email:
            return Response(
                {"detail": "Admin email not configured."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        subject_admin = f"Contact Message from {name}"
        full_message_admin = f"From: {name}\nEmail: {email}\n\nMessage:\n{message}"

        # Send email to admin
        send_mail(
            subject_admin,
            full_message_admin,
            settings.DEFAULT_FROM_EMAIL,
            [admin_email],
            fail_silently=False,
        )

        # Send confirmation email to customer
        subject_customer = "We received your message"
        message_customer = (
            f"Hello {name},\n\n"
            "Thank you for contacting us. We have received your message "
            "and will get back to you soon.\n\n"
            f"Your Message:\n{message}\n\n"
            "Best regards,\nSupport Team"
        )
        send_mail(
            subject_customer,
            message_customer,
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        return Response(
            {"detail": "Message sent successfully."},
            status=status.HTTP_200_OK
        )


class VerifyProductView(APIView):
    MAX_ATTEMPTS = 50

    def get(self, request, serial_number=None):

        # Accept from path OR ?code= OR ?sku=
        code = serial_number or request.query_params.get("code", "").strip() or request.query_params.get("serial_number", "").strip() or request.query_params.get("sku", "").strip()
        print(f"[GET] Code received: {code}")

        if not code:
            return Response(
                {"valid": False, "status": "Code (serial number or SKU) is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return self._verify_code(request, code)

    def post(self, request):
        code = request.data.get("code", "").strip()

        if not code:
            return Response(
                {"valid": False, "status": "Missing 'code' in request."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return self._verify_code(request, code)

    def _verify_code(self, request, code):
        try:
            unit = ProductUnit.objects.get(
                Q(serial_number__iexact=code) | Q(sku__iexact=code),
                is_blocked=False
            )
        except ProductUnit.DoesNotExist:
            return Response(
                {"valid": False, "status": "Serial number or SKU not found or blocked."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"valid": False, "status": f"Unexpected error: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return self._handle_verification(request, unit)

    def _handle_verification(self, request, unit):
        ip = self.get_client_ip(request)
        unit.verification_attempts += 1

        if unit.verification_attempts > self.MAX_ATTEMPTS:
            unit.is_blocked = True
            unit.save()
            result = "Authentic but Blocked due to Excessive Attempts"
            VerificationLog.objects.create(product_unit=unit, ip_address=ip, result=result)

            return Response({
                "valid": False,
                "status": result,
                "attempts": unit.verification_attempts,
                "attempts_left": 0
            }, status=status.HTTP_403_FORBIDDEN)

        unit.save()

        result = (
            "Valid & Authentic"
            if unit.verification_attempts <= 50
            else "Blocked Contact with provider"
        )

        VerificationLog.objects.create(product_unit=unit, ip_address=ip, result=result)

        return Response({
            "valid": True,
            "status": result,
            "serial_number": unit.serial_number,
            "sku": unit.sku,
            "attempts": unit.verification_attempts,
            "attempts_left": max(0, self.MAX_ATTEMPTS - unit.verification_attempts)
        }, status=status.HTTP_200_OK)

    def get_client_ip(self, request):
        xff = request.META.get('HTTP_X_FORWARDED_FOR')
        return xff.split(',')[0] if xff else request.META.get('REMOTE_ADDR')

class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer




