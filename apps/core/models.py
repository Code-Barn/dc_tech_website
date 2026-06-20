from django.db import models


class IntakeRequest(models.Model):
    identity = models.CharField(max_length=255)
    email = models.EmailField()
    telemetry = models.TextField()
    node_path = models.CharField(max_length=100, default="root", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.identity} <{self.email}>"


class CapabilityCard(models.Model):
    title = models.CharField(max_length=255)
    focus = models.TextField()
    tech_tag = models.CharField(max_length=255)
    node_path = models.CharField(max_length=255, default="root", db_index=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class VerifiedImpact(models.Model):
    status_tag = models.CharField(max_length=255)
    quote = models.TextField()
    client_info = models.CharField(max_length=255)
    node_path = models.CharField(max_length=255, default="root", db_index=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.status_tag} — {self.client_info}"


class RemediationLog(models.Model):
    vector = models.CharField(max_length=255)
    remediation = models.TextField()
    node_path = models.CharField(max_length=255, default="root", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        get_latest_by = "created_at"

    def __str__(self):
        return self.vector
