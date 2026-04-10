from django.contrib import admin
from .models import Tag, Profile, ChatMessage


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    search_fields = ["name"]


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "location_area", "is_anonymous", "is_online", "last_seen"]
    search_fields = ["user__username", "location_area", "topic", "vibe"]
    list_filter = ["is_anonymous", "is_online"]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ["sender", "receiver", "timestamp"]
    search_fields = ["sender__username", "receiver__username", "text"]