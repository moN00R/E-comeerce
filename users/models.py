import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser, UserManager as BaseUserManager
from django.contrib.auth.hashers import make_password
from phonenumber_field.modelfields import PhoneNumberField
from safedelete.managers import SafeDeleteManager
from common.audit.models import HistoricalAuditModel
from common.model_fields.document import DocumentField

def user_id_image_path(user, filname):
    return f'users/id_images/{user}_{filname}'


def user_paperwork_path(user, filename):
    return f'users/paperworks_images/{user}_{filename}'



class UserManager(SafeDeleteManager, BaseUserManager):
    def create_user(self, **data):
        if data.get('password'):
            data['password'] = make_password(data['password'])
        if data.get('email'):
            data['email'] = self.normalize_email(data['email'])
        return super().create(**data)
    
    def create_superuser(self, **data):
        data['is_superuser'] = True
        data['is_staff'] = True
        data['is_admin'] = True
        data['email_verified'] = True
        data['phone_number_verified'] = True
        return self.create_user(**data)


class User(AbstractUser, HistoricalAuditModel):

    STATUS_AS_STAFF_CHECKED_BY_NO_ONE = 1
    STATUS_AS_STAFF_CHECKED_BY_AI = 2
    STATUS_AS_STAFF_CHECKED_BY_ADMIN = 3

    STATUS_AS_STAFF_CHECKED_BY_CHOICES = (
        (STATUS_AS_STAFF_CHECKED_BY_NO_ONE, 'By No One'),
        (STATUS_AS_STAFF_CHECKED_BY_AI, 'By AI'),
        (STATUS_AS_STAFF_CHECKED_BY_ADMIN, 'By Admin'),
    )

    STAFF_OWNER = 1
    STAFF_EMPLOYEE = 2
    STAFF_NOT = 3

    STAFF_TYPE_CHOICES = (
        (STAFF_OWNER, 'Owner'),
        (STAFF_EMPLOYEE, 'Employee'),
        (STAFF_NOT, 'Not Staff'),
    )

    STATUS_AS_STAFF_NOT = 1
    STATUS_AS_STAFF_NEW = 2
    STATUS_AS_STAFF_ACCEPTED = 3
    STATUS_AS_STAFF_REJECTED = 4

    STATUS_AS_STAFF_CHOICES = (
        (STATUS_AS_STAFF_NOT, 'Not Staff'),
        (STATUS_AS_STAFF_NEW, 'New'),
        (STATUS_AS_STAFF_REJECTED, 'Rejected'),
        (STATUS_AS_STAFF_ACCEPTED, 'Accepted'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    first_login = models.DateTimeField(null=True, blank=True)
    last_refresh = models.DateTimeField(null=True, blank=True)
     
    email = models.CharField(max_length=255)
    email_code = models.CharField(max_length=500, null=True, blank=True)
    email_code_time = models.DateTimeField(null=True, blank=True)
    email_code_is_valid = models.BooleanField(default=False)
    email_verified = models.BooleanField(default=False)

    phone_number = PhoneNumberField()
    phone_number_verified = models.BooleanField(default=False)
    phone_number_code = models.CharField(max_length=500, null=True, blank=True)
    phone_number_code_time = models.DateTimeField(null=True, blank=True)
    phone_number_code_is_valid = models.BooleanField(default=False)
    
    password = models.CharField(max_length=128, null=True, blank=True)
    reset_password_code = models.CharField(max_length=500, null=True, blank=True)
    reset_password_code_time = models.DateTimeField(null=True, blank=True)
    reset_password_code_is_valid = models.BooleanField(default=False)

    id_image = DocumentField(max_length=500, null=True, blank=True, upload_to=user_id_image_path)
    paperwork_image = DocumentField(max_length=500, null=True, blank=True, upload_to=user_paperwork_path)

    is_active = models.BooleanField(default=True)
    language_code = models.CharField(max_length=10, null=True, blank=True)

    is_admin = models.BooleanField(default=False)
    is_customer = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_driver = models.BooleanField(default=False)

    staff_type = models.IntegerField(choices=STAFF_TYPE_CHOICES, default=STAFF_NOT)
    status_as_staff = models.IntegerField(choices=STATUS_AS_STAFF_CHOICES, default=STATUS_AS_STAFF_NOT)
    rejection_message = models.TextField(null=True, blank=True)    

    stats_as_staff_checked_by = models.PositiveIntegerField(choices=STATUS_AS_STAFF_CHECKED_BY_CHOICES, default=STATUS_AS_STAFF_CHECKED_BY_NO_ONE)


    objects = UserManager()
    USERNAME_FIELD = 'id'
    REQUIRED_FIELDS = []

    username = None
    first_name = None
    last_name = None

    def __str__(self) -> str:
        return f'({self.id} - {self.email} - {self.phone_number})'

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=['email'],
                condition=models.Q(deleted__isnull=True),
                name='unique_active_email',
            ),
            models.UniqueConstraint(
                fields=['phone_number'],
                condition=models.Q(deleted__isnull=True),
                name='unique_active_phone_number',
            ),
        ]
