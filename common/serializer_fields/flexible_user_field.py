from uuid import UUID
from rest_framework import serializers
from users.models import User
from users.serializers.user.main import UpdateFullUserSerializer
from users.serializers.user.nested import SmallUserSerializer


class FlexibleUserField(serializers.Field):
    def to_internal_value(self, data):
        if not data:
            raise serializers.ValidationError("This field is required.")

        try:
            UUID(str(data))
            user = User.objects.filter(id=data).first()
            if not user:
                raise serializers.ValidationError("User not found.")
            return {"action": "link_existing", "user_instance": user}
        except (ValueError, TypeError):
            pass

        if isinstance(data, dict):
            parent_profile_instance = self.root.instance
            user_instance = parent_profile_instance.user if parent_profile_instance else None
            user_serializer = UpdateFullUserSerializer(instance=user_instance,data=data,partial=True,context=self.context)
            
            user_serializer.is_valid(raise_exception=True)
            
            return {"action": "process_via_serializer", "serializer": user_serializer}

        raise serializers.ValidationError("User field must be a valid UUID string or an object dictionary.")

    def to_representation(self, value):
        return SmallUserSerializer(value, context=self.context).data
