import uuid

from django.db import models
from django.db.models import Q

from . import domain

class Team(models.Model):
    # Reserved internal keys identify individual registrations and their assignment history.
    SOLO_PREFIX = domain.SOLO_PREFIX
    ASSIGNED_PREFIX = domain.ASSIGNED_PREFIX

    @property
    def is_individual(self):
        return self.name_key.startswith(self.SOLO_PREFIX)

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    registration_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    name = models.CharField(max_length=80)
    name_key = models.CharField(max_length=255, unique=True, editable=False)
    leader_email = models.EmailField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    consent_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def registration_code(self):
        return f"MC-{self.registration_id.hex.upper()}"

    def __str__(self):
        return self.name


class Member(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="members")
    full_name = models.CharField(max_length=120)
    student_id = models.CharField(max_length=12, unique=True)
    major = models.CharField(max_length=120)
    whatsapp = models.CharField(max_length=16)
    academic_year = models.PositiveSmallIntegerField(null=True, blank=True)
    is_leader = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    paid_by = models.CharField(max_length=150, blank=True, default='')

    class Meta:
        ordering = ["-is_leader", "id"]
        constraints = [
            models.UniqueConstraint(fields=["team"], condition=Q(is_leader=True), name="one_leader_per_team"),
        ]

    def __str__(self):
        return self.full_name


class AuditEvent(models.Model):
    """Append-only application audit history; identifiers survive record deletion."""

    class Action(models.TextChoices):
        PAY_MEMBER = "pay_member", "Confirm member payment"
        UNPAY_MEMBER = "unpay_member", "Revoke member payment"
        PAY_TEAM = "pay_team", "Confirm team payment"
        ASSIGN_INDIVIDUAL = "assign_individual", "Assign individual"
        FORM_TEAM = "form_team", "Form team"
        ADD_MEMBER = "add_member", "Add member"
        APPROVE = "approve", "Approve team"
        REJECT = "reject", "Reject team"
        PENDING = "pending", "Return to pending"
        DELETE_TEAM = "delete_team", "Delete registration"
        EXPORT_CSV = "export_csv", "Export registrations"

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    actor = models.CharField(max_length=150, db_index=True)
    actor_id = models.CharField(max_length=64, blank=True, default="")
    operator_name = models.CharField(max_length=150, blank=True, default="", db_index=True)
    action = models.CharField(max_length=32, choices=Action.choices, db_index=True)
    channel = models.CharField(max_length=24, default="operations")
    team_id = models.PositiveBigIntegerField(null=True, blank=True)
    member_id = models.PositiveBigIntegerField(null=True, blank=True)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    changed = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["team_id", "-created_at"], name="audit_team_time_idx")]
        verbose_name = "Audit event"
        verbose_name_plural = "Audit trail"

    def __str__(self):
        return f"{self.action} · {self.actor} · {self.pk}"
