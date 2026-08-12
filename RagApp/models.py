from django.db import models

class UserAccount(models.Model):
    username = models.CharField(max_length=50, unique=True, primary_key=True)
    password = models.CharField(max_length=128)
    contact_no = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=70, blank=True, null=True)
    address = models.CharField(max_length=150, blank=True, null=True)

    def __str__(self):
        return self.username

class UploadedDocument(models.Model):
    username = models.CharField(max_length=50)
    document_name = models.CharField(max_length=300)
    upload_date = models.DateField(auto_now_add=True)
    file_path = models.CharField(max_length=500, blank=True, null=True)

    def __str__(self):
        return f"{self.document_name} ({self.username})"
