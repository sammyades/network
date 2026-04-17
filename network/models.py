from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    following = models.ManyToManyField(
        "self", 
        symmetrical=False, 
        blank=True, 
        related_name="followers"
    )
    
class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name="liked_posts", blank=True)


    def __str__(self):
        return f"Post {self.id} by {self.user.username}"

    def serialize(self):
        return {
            "id": self.id,
            "user": self.user.username,
            "content": self.content,
            "timestamp": self.timestamp.strftime("%b %d %Y, %I:%M %p"),
            "like": self.post_likes.count()
        }


