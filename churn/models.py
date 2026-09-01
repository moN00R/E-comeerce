from django.conf import settings
from django.db import models
from common.audit.models import HistoricalAuditModel


class ChurnPrediction(HistoricalAuditModel):
    RISK_LOW = 1
    RISK_MEDIUM = 2
    RISK_HIGH = 3

    RISK_BAND_CHOICES = (
        (RISK_LOW, 'Low'),
        (RISK_MEDIUM, 'Medium'),
        (RISK_HIGH, 'High'),
    )

    ACTION_NONE = 1
    ACTION_REMIND = 2
    ACTION_GIFT = 3

    SUGGESTED_ACTION_CHOICES = (
        (ACTION_NONE, 'No action needed'),
        (ACTION_REMIND, 'Send a reminder notification'),
        (ACTION_GIFT, 'Send a gift / reward'),
    )

    STATUS_PENDING = 1
    STATUS_REMINDER_SENT = 2
    STATUS_GIFT_SENT = 3
    STATUS_DISMISSED = 4

    ADMIN_ACTION_STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending review'),
        (STATUS_REMINDER_SENT, 'Reminder sent'),
        (STATUS_GIFT_SENT, 'Gift sent'),
        (STATUS_DISMISSED, 'Dismissed'),
    )

    SCORED_WITH_MODEL = 'model'
    SCORED_WITH_RULE_BASED = 'rule_based'

    SCORED_WITH_CHOICES = (
        (SCORED_WITH_MODEL, 'Trained model'),
        (SCORED_WITH_RULE_BASED, 'Rule-based heuristic'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='churn_prediction',
    )

    risk_score = models.FloatField(help_text='Probability of churn, from 0 (safe) to 1 (already gone).')
    risk_band = models.PositiveIntegerField(choices=RISK_BAND_CHOICES)
    suggested_action = models.PositiveIntegerField(choices=SUGGESTED_ACTION_CHOICES, default=ACTION_NONE)
    scored_with = models.CharField(max_length=20, choices=SCORED_WITH_CHOICES, default=SCORED_WITH_RULE_BASED)
    features_snapshot = models.JSONField(default=dict, blank=True)
    computed_at = models.DateTimeField()

    admin_action_status = models.PositiveIntegerField(choices=ADMIN_ACTION_STATUS_CHOICES, default=STATUS_PENDING)
    action_taken_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name='churn_actions_taken',
        null=True,
        blank=True,
    )
    action_taken_at = models.DateTimeField(null=True, blank=True)
    action_note = models.TextField(null=True, blank=True)
    gift_code = models.CharField(max_length=20, null=True, blank=True)

    last_alerted_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='Last time an admin alarm was raised for this customer while at HIGH risk.',
    )

    def __str__(self):
        return f'{self.user} — risk {self.risk_score:.2f} ({self.get_risk_band_display()})'
