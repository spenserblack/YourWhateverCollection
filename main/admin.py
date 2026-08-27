from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from .models import Collection, Item, User


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ("name",)
    list_display_links = ("name",)
    list_filter = ("visibility",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("name",)
    list_display_links = ("name",)
    list_filter = ("visibility",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("pk", "username", "display_name", "email")
    list_display_links = ("pk", "username")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("username", "display_name", "email")
    exclude = ("password",)
    autocomplete_fields = ("groups",)
    readonly_fields = ("identicon", "last_login", "date_joined")

    fieldsets = (
        (None, {"fields": ("username",)}),
        (
            _("Personal info"),
            {"fields": ("display_name", "email", "picture", "identicon")},
        ),
        (
            _("Permissions"),
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        (_("Important dates"), {"fields": ("last_login", "date_joined")}),
    )
