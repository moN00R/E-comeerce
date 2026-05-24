from rest_framework import serializers
from users.models import User
from users.serializers.group.nested import SmallGroupSerializer


class AuthUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            
            'is_active',
            'is_superuser',
            'is_admin',
            'is_provider',
            'is_customer',
            

            'date_joined',
            'first_login',
            'last_login',
            'last_refresh',

            'email',
            'email_verified',

            'phone_number',
            'phone_number_verified',

            'id_image',
            'paperwork_image',

            'status_as_provider',
            'stats_as_provider_checked_by',
            'rejection_message',

            'language_code',
            
            'groups',
            'all_permissions_full_names',
        )

    groups = serializers.SerializerMethodField()
    all_permissions_full_names = serializers.SerializerMethodField()
    
    def get_groups(self, user: User):
        return SmallGroupSerializer(user.groups.all(), many=True, context=self.context).data

    def get_all_permissions_full_names(self, user: User):
        return user.get_all_permissions()
