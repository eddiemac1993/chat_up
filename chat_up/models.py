from django.db import models
from django.contrib.auth.models import User


class Tag(models.Model):
    """Interests like 'Coding', 'Music', 'Hiking'"""
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    vibe = models.CharField(max_length=255, blank=True)
    topic = models.CharField(max_length=100, blank=True)

    # Simple area selection
    location_area = models.CharField(max_length=100, blank=True, null=True)

    # Many-to-Many for interests matching
    interests = models.ManyToManyField(Tag, blank=True)

    # Anonymous mode feature
    is_anonymous = models.BooleanField(default=False)

    avatar_color = models.CharField(max_length=20, default="blue")
    is_online = models.BooleanField(default=False)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} (Anonymous)" if self.is_anonymous else self.user.username


class ChatMessage(models.Model):
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="sent_messages"
    )
    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="received_messages"
    )
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["timestamp"]

    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username}"
