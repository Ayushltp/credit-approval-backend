from rest_framework import generics, status
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction
from django.db.models import Sum
from .models import Loan
from .serializers import LoanSerializer, LoanEligibilitySerializer
from customers.models import Customer
import datetime


class LoanEligibilityView(generics.CreateAPIView):
    serializer_class = LoanEligibilitySerializer

    def _calculate_credit_score(self, customer, loan_amount):
        # Get customer's loan history
        loans = Loan.objects.filter(customer=customer)
        
        if not loans.exists():
            return 50  # Default score for new customers
        
        score = 0
        current_year = timezone.now().year
        
        # Past loans paid on time (0-20 points)
        total_emis = sum(loan.tenure for loan in loans)
        if total_emis > 0:
            on_time_ratio = sum(loan.emis_paid_on_time for loan in loans) / total_emis
            score += int(on_time_ratio * 20)
        
        # Number of past loans (0-20 points)
        num_loans = loans.count()
        score += min(num_loans * 5, 20)
        
        # Loan activity in current year (0-20 points)
        current_year_loans = loans.filter(start_date__year=current_year)
        if not current_year_loans.exists():
            score += 20
        
        # Total approved volume vs requested amount (0-40 points)
        approved_total = sum(float(loan.loan_amount) for loan in loans)
        if approved_total > 0:
            volume_ratio = float(loan_amount) / approved_total
            if volume_ratio <= 1:
                score += 40
            else:
                score += int(40 / volume_ratio)
        
        # Check if current loans exceed approved limit
        current_debt = customer.current_debt
        if current_debt + float(loan_amount) > float(customer.approved_limit):
            return 0
        
        return min(score, 100)

    def _get_corrected_interest_rate(self, credit_score, interest_rate):
        if credit_score > 50:
            return interest_rate
        elif credit_score > 30:
            return max(12.0, float(interest_rate))
        elif credit_score > 10:
            return max(16.0, float(interest_rate))
        return None

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        customer = get_object_or_404(Customer, id=serializer.validated_data['customer_id'])
        loan_amount = serializer.validated_data['loan_amount']
        interest_rate = serializer.validated_data['interest_rate']
        tenure = serializer.validated_data['tenure']
        
        # Calculate credit score
        credit_score = self._calculate_credit_score(customer, loan_amount)
        
        # Get corrected interest rate based on credit score
        corrected_interest_rate = self._get_corrected_interest_rate(credit_score, interest_rate)
        
        # Check EMI sum against monthly income
        monthly_income = float(customer.monthly_income)
        current_emis = Loan.objects.filter(
            customer=customer,
            status='APPROVED'
        ).aggregate(total_emi=Sum('monthly_installment'))['total_emi'] or 0
        
        # Calculate new EMI
        r = (corrected_interest_rate or interest_rate) / (12 * 100)
        emi = (float(loan_amount) * r * pow(1 + r, tenure)) / (pow(1 + r, tenure) - 1)
        
        total_emi_percentage = ((current_emis + emi) / monthly_income) * 100
        
        approval_status = (
            credit_score > 10 
            and corrected_interest_rate is not None
            and total_emi_percentage <= 50
        )
        
        return Response({
            'customer_id': customer.id,
            'approval': approval_status,
            'interest_rate': corrected_interest_rate if approval_status else None,
            'corrected_interest_rate': corrected_interest_rate if corrected_interest_rate != interest_rate else None,
            'tenure': tenure,
            'monthly_installment': round(emi, 2) if approval_status else None
        })


class CreateLoanView(generics.CreateAPIView):
    serializer_class = LoanSerializer
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        # First check eligibility
        eligibility = LoanEligibilityView()
        eligibility_response = eligibility.create(request)
        
        if not eligibility_response.data['approval']:
            return Response({
                'loan_id': None,
                'status': 'REJECTED',
                'message': 'Loan not approved',
                'monthly_installment': None
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create loan with approved terms
        loan_data = {
            'customer': request.data['customer_id'],
            'loan_amount': request.data['loan_amount'],
            'interest_rate': eligibility_response.data['interest_rate'],
            'tenure': request.data['tenure'],
        }
        
        serializer = self.get_serializer(data=loan_data)
        serializer.is_valid(raise_exception=True)
        loan = serializer.save(status='APPROVED')
        
        # Update customer's current debt
        customer = loan.customer
        customer.current_debt += float(loan.loan_amount)
        customer.save()
        
        return Response({
            'loan_id': loan.id,
            'status': 'APPROVED',
            'message': 'Loan approved successfully',
            'monthly_installment': loan.monthly_installment
        }, status=status.HTTP_201_CREATED)


class ViewLoanView(generics.RetrieveAPIView):
    serializer_class = LoanSerializer
    queryset = Loan.objects.all()
    lookup_url_kwarg = 'loan_id'


class CustomerLoansView(generics.ListAPIView):
    serializer_class = LoanSerializer
    
    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Loan.objects.filter(
            customer_id=customer_id,
            status='APPROVED'
        )