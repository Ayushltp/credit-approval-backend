from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from customers.models import Customer
from loans.models import Loan
from decimal import Decimal


class CustomerRegistrationTests(APITestCase):
    def test_create_customer(self):
        """Test customer registration."""
        url = reverse('customer-register')
        data = {
            'first_name': 'John',
            'last_name': 'Doe',
            'age': 30,
            'monthly_income': 50000,
            'phone_number': '1234567890'
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(response.data['approved_limit'], 1800000)
        self.assertEqual(response.data['name'], 'John Doe')


class LoanTests(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            first_name='John',
            last_name='Doe',
            age=30,
            monthly_income=50000,
            phone_number='1234567890',
            approved_limit=1800000
        )

    def test_check_loan_eligibility(self):
        """Test loan eligibility check."""
        url = reverse('check-eligibility')
        data = {
            'customer_id': self.customer.id,
            'loan_amount': 100000,
            'interest_rate': 12,
            'tenure': 12
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['approval'])
        self.assertIsNotNone(response.data['monthly_installment'])

    def test_create_loan(self):
        """Test loan creation."""
        url = reverse('create-loan')
        data = {
            'customer_id': self.customer.id,
            'loan_amount': 100000,
            'interest_rate': 12,
            'tenure': 12
        }
        
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Loan.objects.count(), 1)
        self.assertEqual(response.data['status'], 'APPROVED')
        self.assertIsNotNone(response.data['loan_id'])
        self.assertIsNotNone(response.data['monthly_installment'])