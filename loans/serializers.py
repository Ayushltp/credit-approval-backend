from rest_framework import serializers
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from .models import Loan
from customers.serializers import CustomerSerializer
import math


class LoanSerializer(serializers.ModelSerializer):
    customer_details = CustomerSerializer(source='customer', read_only=True)
    repayments_left = serializers.SerializerMethodField()

    class Meta:
        model = Loan
        fields = [
            'id', 'customer', 'customer_details', 'loan_amount',
            'interest_rate', 'tenure', 'monthly_installment',
            'emis_paid_on_time', 'start_date', 'end_date',
            'status', 'repayments_left', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'monthly_installment', 'end_date',
            'status', 'created_at', 'updated_at'
        ]

    def get_repayments_left(self, obj):
        if obj.status == 'CLOSED':
            return 0
        total_months = obj.tenure
        months_passed = relativedelta(timezone.now().date(), obj.start_date).months
        return max(0, total_months - months_passed)

    def validate(self, data):
        # Calculate monthly_installment using compound interest formula
        P = float(data['loan_amount'])
        r = float(data['interest_rate']) / (12 * 100)  # monthly interest rate
        n = data['tenure']  # number of months
        
        # EMI = P * r * (1+r)^n / ((1+r)^n - 1)
        monthly_installment = (P * r * math.pow(1 + r, n)) / (math.pow(1 + r, n) - 1)
        data['monthly_installment'] = round(monthly_installment, 2)
        
        # Calculate end_date
        start_date = data.get('start_date', timezone.now().date())
        data['end_date'] = start_date + relativedelta(months=data['tenure'])
        
        return data


class LoanEligibilitySerializer(serializers.Serializer):
    customer_id = serializers.IntegerField()
    loan_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    interest_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    tenure = serializers.IntegerField(min_value=1, max_value=360)

    class Meta:
        fields = ['customer_id', 'loan_amount', 'interest_rate', 'tenure']