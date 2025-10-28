# Credit Approval System

A Django-based Credit Approval System that provides APIs for customer registration, loan eligibility checks, and loan management.

## Features

- Customer registration with automatic credit limit calculation
- Loan eligibility check with credit scoring
- Loan creation and management
- Background data ingestion using Celery
- RESTful APIs with proper validation and error handling
- Docker-based deployment

## Tech Stack

- Python 3.10+
- Django 4+
- Django REST Framework
- PostgreSQL
- Celery
- Redis
- Docker & Docker Compose
- Swagger/OpenAPI for documentation

## API Endpoints

- `POST /api/register` - Register a new customer
- `POST /api/check-eligibility` - Check loan eligibility
- `POST /api/create-loan` - Create a new loan
- `GET /api/view-loan/<loan_id>` - View loan details
- `GET /api/view-loans/<customer_id>` - View all loans for a customer

## Setup & Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. Create a .env file:
   ```
   DEBUG=True
   SECRET_KEY=your-secret-key
   ALLOWED_HOSTS=localhost,127.0.0.1

   DB_NAME=credit_db
   DB_USER=postgres
   DB_PASSWORD=postgres
   DB_HOST=db
   DB_PORT=5432

   REDIS_HOST=redis
   REDIS_PORT=6379
   ```

3. Place your data files:
   - Put `customer_data.xlsx` and `loan_data.xlsx` in the project root

4. Build and run with Docker:
   ```bash
   docker-compose up --build
   ```

5. Access the application:
   - API: http://localhost:8000/api/
   - Admin: http://localhost:8000/admin/
   - API Documentation: http://localhost:8000/swagger/

## Testing

Run the tests using:
```bash
docker-compose run web python manage.py test
```

## API Documentation

Full API documentation is available at the `/swagger/` endpoint when the server is running.

## Data Models

### Customer
- id
- first_name
- last_name
- age
- phone_number
- monthly_income
- approved_limit
- current_debt

### Loan
- id
- customer (FK)
- loan_amount
- interest_rate
- tenure
- monthly_installment
- emis_paid_on_time
- start_date
- end_date

## Contributing

Please read CONTRIBUTING.md for details on our code of conduct and the process for submitting pull requests.

## License

This project is licensed under the MIT License - see the LICENSE file for details.