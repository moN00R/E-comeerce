from django.db import models
from django.conf import settings
from common.audit.models import HistoricalAuditModel
from common.model_fields.birthdate import BirthdateField 


class UserProfile(HistoricalAuditModel):
    MAX_ADDRESSES_PER_USER = 5  

    GENDER_MALE = 1
    GENDER_FEMALE = 2
    GENDER_UNKNOWN = 3

    GENDER_CHOICES = (
        (GENDER_MALE, 'Male'),
        (GENDER_FEMALE, 'Female'),
        (GENDER_UNKNOWN, 'Unknown'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='user_profile')
    
<<<<<<< HEAD
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    first_name = models.CharField(max_length=500)
    last_name = models.CharField(max_length=500)

    address = models.CharField(max_length=100, blank=True) # it should be a relation to another model but for simplicity we will keep it as a char field for now 
=======
    first_name = models.CharField(max_length=500)
    last_name = models.CharField(max_length=500)
>>>>>>> f61813c87e41d68a458f058c4191d7d7f1981884
    birth_date = BirthdateField(null=True, blank=True)
    gender = models.IntegerField(choices=GENDER_CHOICES, default=GENDER_MALE)

    def __str__(self):
        return f'{self.first_name} {self.last_name}'
