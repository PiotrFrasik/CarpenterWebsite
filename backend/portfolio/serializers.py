from rest_framework import serializers

from .models import Project, ProjectImage


class ProjectImageSerializer(serializers.ModelSerializer):
    thumb = serializers.CharField(source="thumb.url", read_only=True)
    full = serializers.CharField(source="full.url", read_only=True)
    alt = serializers.SerializerMethodField()

    class Meta:
        model = ProjectImage
        fields = ["thumb", "full", "alt"]

    def get_alt(self, obj):
        return obj.alt or obj.project.title


class ProjectSerializer(serializers.ModelSerializer):
    images = ProjectImageSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = ["id", "title", "category", "material", "images"]
