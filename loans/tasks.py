import os
import pandas as pd
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from dateutil.parser import parse
from customers.models import Customer
from .models import Loan


@shared_task
def import_loan_data():
    """Import loan data from CSV file."""
    try:
        # Read the CSV file
        df = pd.read_csv('loan_data.csv')
        processed = 0
        
        for _, row in df.iterrows():
            try:
                customer = Customer.objects.get(id=row.get('customer_id'))
                
                loan_data = {
                    'customer': customer,
                    'loan_amount': float(row.get('loan_amount', 0)),
                    'interest_rate': float(row.get('interest_rate', 0)),
                    'tenure': int(row.get('tenure', 0)),
                    'monthly_installment': float(row.get('monthly_payment', 0)),
                    'emis_paid_on_time': int(row.get('emis_paid_on_time', 0)),
                    'start_date': parse(str(row.get('date'))).date(),
                    'end_date': parse(str(row.get('date'))).date() + pd.DateOffset(months=int(row.get('tenure', 0))),
                    'status': 'APPROVED'
                }
                
                Loan.objects.create(**loan_data)
                processed += 1
                
                # Update customer's current debt
                customer.current_debt = float(customer.current_debt) + float(loan_data['loan_amount'])
                customer.save()
                
            except Customer.DoesNotExist:
                continue
            except Exception as e:
                print(f"Error processing loan: {str(e)}")
                continue
        
        return f"Successfully processed {processed} loan records"
    except Exception as e:
        return f"Error processing loan data: {str(e)}"