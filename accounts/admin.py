# from django.contrib import admin
# from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
# from django.utils.translation import gettext_lazy as _
# from .models import CustomUser, Address
# from django.utils.text import slugify
#
# # @admin.register(CustomUser)
# # class CustomUserAdmin(BaseUserAdmin):
# #     model = CustomUser
# #
# #     list_display = ('email', 'first_name', 'last_name', 'u_name', 'is_staff', 'is_active')
# #     list_filter = ('is_staff', 'is_active')
# #
# #     readonly_fields = ('last_login', 'date_joined')
# #
# #     fieldsets = (
# #         (None, {'fields': ('email', 'password')}),
# #         (_('Personal Info'), {
# #             'fields': (
# #                 'first_name', 'last_name', 'u_name', 'phone', 'profile_image', 'bio',
# #                 'facebook', 'instagram', 'twitter', 'youtube', 'github', 'linkedin',
# #                 'company', 'job_title', 'location',
# #             )
# #         }),
# #         (_('Permissions'), {
# #             'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
# #         }),
# #         (_('Important Dates'), {'fields': ('last_login', 'date_joined')}),
# #     )
# #
# #     add_fieldsets = (
# #         (None, {
# #             'classes': ('wide',),
# #             'fields': (
# #                 'email', 'first_name', 'last_name', 'password1', 'password2',
# #                 'is_staff', 'is_active'
# #             ),
# #         }),
# #     )
# #
# #     search_fields = ('email', 'first_name', 'last_name', 'u_name')
# #     ordering = ('email',)
# #     filter_horizontal = ('groups', 'user_permissions')
#
#
# @admin.register(CustomUser)
# class CustomUserAdmin(BaseUserAdmin):
#     list_display = ('email', 'first_name', 'last_name', 'u_name', 'is_staff', 'is_active')
#     list_filter = ('is_staff', 'is_active', 'is_superuser')
#     search_fields = ('email', 'first_name', 'last_name', 'u_name')
#     ordering = ('email',)
#
#     fieldsets = (
#         (None, {'fields': ('email', 'password')}),
#         ('Personal Info', {'fields': (
#             'first_name', 'last_name', 'u_name', 'phone', 'profile_image', 'bio',
#             'company', 'job_title', 'location',
#             'facebook', 'instagram', 'twitter', 'youtube', 'github', 'linkedin'
#         )}),
#         ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
#         ('Important dates', {'fields': ('last_login',)}),
#     )
#
#     add_fieldsets = (
#         (None, {
#             'classes': ('wide',),
#             'fields': ('email', 'first_name', 'last_name', 'password1', 'password2', 'is_staff', 'is_active'),
#         }),
#     )
#
#     readonly_fields = ('u_name', 'last_login')
#
#     def save_model(self, request, obj, form, change):
#         if not obj.u_name and obj.first_name and obj.last_name:
#             base_u_name = slugify(f"{obj.first_name}{obj.last_name}")
#             u_name = base_u_name
#             counter = 1
#             while CustomUser.objects.filter(u_name=u_name).exists():
#                 u_name = f"{base_u_name}{counter}"
#                 counter += 1
#             obj.u_name = u_name
#         super().save_model(request, obj, form, change)
#
# @admin.register(Address)
# class AddressAdmin(admin.ModelAdmin):
#     list_display = ('user', 'address', 'city', 'state', 'country', 'postal_code')
