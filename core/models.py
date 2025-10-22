from django.db import models
from django.contrib.auth.models import User

class UserQuota(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    max_storage_mb = models.IntegerField(default=500)
    used_storage_mb = models.FloatField(default=0.0)

class FileUpload(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)
    file_size_mb = models.FloatField()
    s3_url = models.URLField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

class FileLog(models.Model):
    ACTIONS = [('upload', 'Upload'), ('delete', 'Delete'), ('modify', 'Modify')]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(choices=ACTIONS, max_length=10)
    file_name = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)