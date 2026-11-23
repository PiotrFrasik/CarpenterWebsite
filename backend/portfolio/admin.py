from django.contrib import admin

from .models import Project, ProjectImage


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    inlines = [ProjectImageInline]
    list_display = ["title", "category", "order", "is_published"]
    list_editable = ["order", "is_published"]
    list_filter = ["category", "is_published"]
