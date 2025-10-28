from rest_framework import serializers
from .models import Customer


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = [
            'id', 'first_name', 'last_name', 'age', 'phone_number',
            'monthly_income', 'approved_limit', 'current_debt',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'approved_limit', 'current_debt', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Calculate approved_limit before saving
        monthly_income = validated_data.get('monthly_income')
        validated_data['approved_limit'] = round(36 * float(monthly_income), -5)
        return super().create(validated_data)