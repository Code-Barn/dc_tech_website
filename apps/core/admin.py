from django.contrib import admin

from core.models import IntakeRequest


@admin.register(IntakeRequest)
class IntakeRequestAdmin(admin.ModelAdmin):
    list_display = ("identity", "email", "node_path", "created_at")
    list_filter = ("node_path", "created_at")
    search_fields = ("identity", "email", "telemetry")
    ordering = ("-created_at",)
    readonly_fields = ("created_at",)
