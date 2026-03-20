from django.db import models
from django.contrib.auth.models import User
import uuid
# Create your models here.

class PasswordReset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    reset_id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    created_when = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"password reset for {self.user.username} at {self.created_when}"