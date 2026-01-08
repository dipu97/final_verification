from django.urls import path

from .views import (
    ProductListView,
    ProductDetailView,
    ProductSearchView,
    HomepageDataView,
    ContactView,VerifyProductView,CategoryListView
)
urlpatterns = [
    # GET via serial number in URL (e.g., from QR code scan)
    path('verify/<str:serial_number>/', VerifyProductView.as_view(), name='verify-product-by-serial'),

path('verify/', VerifyProductView.as_view(), name='verify-query'),
    path('categories/', CategoryListView.as_view(), name='category-list'),

path('products/', ProductListView.as_view(), name='product-list'),

    # Single product view
    path('products/<uuid:id>/', ProductDetailView.as_view(), name='product-detail'),

    # Universal search
    path('products/search/', ProductSearchView.as_view(), name='product-search'),

    # Homepage latest products
    path('products/home/', HomepageDataView.as_view(), name='homepage-data'),

    # Contact form
    path('contact/', ContactView.as_view(), name='contact'),
]
