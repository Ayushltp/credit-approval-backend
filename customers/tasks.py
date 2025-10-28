import os
import pandas as pd
from celery import shared_task
from django.conf import settings
from .models import Customer


@shared_task
def import_customer_data():
    """Import customer data from CSV file."""
    try:
        # Read the CSV file
        df = pd.read_csv('customer_data.csv')
        
        for _, row in df.iterrows():
            customer_data = {
                'first_name': row['first_name'],
                'last_name': row['last_name'],
                'age': int(row['age']),
                'phone_number': str(row['phone_number']),
                'monthly_income': float(row['monthly_income']),
            }
            
            # Create or update customer
            customer, created = Customer.objects.update_or_create(
                phone_number=customer_data['phone_number'],
                defaults={
                    **customer_data,
                    'approved_limit': round(36 * customer_data['monthly_income'], -5)
                }
            )
        
        return f"Successfully processed {len(df)} customer records"
    except Exception as e:
        return f"Error processing customer data: {str(e)}"