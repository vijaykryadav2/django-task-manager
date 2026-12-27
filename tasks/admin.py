from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "priority", "is_completed", "due_date", "created_at")
    list_filter = ("is_completed", "priority", "created_at")
    search_fields = ("title", "description", "user__username")
    raw_id_fields = ("user",)
    actions = ["mark_completed", "mark_pending"]

    @admin.action(description="Mark selected tasks as done")
    def mark_completed(self, request, queryset):
        for task in queryset:
            task.is_completed = True
            task.save()

    @admin.action(description="Mark selected tasks as pending")
    def mark_pending(self, request, queryset):
        queryset.update(is_completed=False, completed_at=None)


admin.site.site_header = "Task Manager Admin"
