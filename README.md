# Raseed - Invoice & Billing System

A professional Django-based invoice and billing management system that showcases strong backend engineering skills. This project demonstrates expertise in Django, REST APIs, PDF generation, and email automation.

## Features

### Core Functionality
- **User Authentication**: Secure registration and login system
- **Client Management**: Full CRUD operations for client information
- **Item/Product Management**: Manage services and products with pricing
- **Invoice Management**: Create, edit, and manage invoices with multiple items
- **Automatic Calculations**: Auto-calculates subtotal, tax, and total amounts
- **PDF Generation**: Generate professional PDF invoices using WeasyPrint
- **Email Integration**: Send invoices directly to clients via email
- **REST API**: Complete RESTful API with JWT authentication using Django REST Framework

### Technical Highlights
- Django 4.2+ with best practices
- Django REST Framework for API endpoints
- JWT authentication for API access
- PDF generation with WeasyPrint
- Email automation with Django's email backend
- Responsive Bootstrap 5 UI
- SQLite for development (easily switchable to PostgreSQL)

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd Raseed
```

### 2. Create and Activate Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root (copy from `.env.example`):

```bash
# On Windows
copy .env.example .env

# On Linux/Mac
cp .env.example .env
```

Then edit `.env` and update the following:
- `SECRET_KEY`: Generate a new secret key for production
- `EMAIL_HOST_USER`: Your Brevo SMTP login email
- `EMAIL_HOST_PASSWORD`: Your Brevo SMTP key
- `DEFAULT_FROM_EMAIL`: Your verified sender email in Brevo

**Note:** The `.env` file is already in `.gitignore` and won't be committed to version control.

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000/`

## Usage Guide

### Getting Started

1. **Register an Account**: Navigate to the registration page and create your account
2. **Login**: Use your credentials to access the dashboard
3. **Add Clients**: Go to Clients section and add your clients
4. **Add Items**: Create items/products with descriptions and prices
5. **Create Invoices**: 
   - Select a client
   - Add items with quantities
   - Set tax rate and due date
   - System automatically calculates totals
6. **Generate PDF**: Click "Generate PDF" to download invoice as PDF
7. **Send Email**: Click "Send Email" to email the invoice to the client

### API Usage

The REST API is available at `/api/` with the following endpoints:

#### Authentication
- `POST /api/token/` - Obtain JWT token (username, password)
- `POST /api/token/refresh/` - Refresh JWT token

#### Clients
- `GET /api/clients/` - List all clients
- `POST /api/clients/` - Create a client
- `GET /api/clients/{id}/` - Get client details
- `PUT /api/clients/{id}/` - Update client
- `DELETE /api/clients/{id}/` - Delete client

#### Items
- `GET /api/items/` - List all items
- `POST /api/items/` - Create an item
- `GET /api/items/{id}/` - Get item details
- `PUT /api/items/{id}/` - Update item
- `DELETE /api/items/{id}/` - Delete item

#### Invoices
- `GET /api/invoices/` - List all invoices
- `POST /api/invoices/` - Create an invoice
- `GET /api/invoices/{id}/` - Get invoice details
- `PUT /api/invoices/{id}/` - Update invoice
- `DELETE /api/invoices/{id}/` - Delete invoice
- `GET /api/invoices/{id}/pdf/` - Generate PDF
- `POST /api/invoices/{id}/send_email/` - Send invoice via email

#### Example API Request

```bash
# Get JWT token
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'

# List clients (use the access token from above)
curl -X GET http://127.0.0.1:8000/api/clients/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Project Structure

```
Raseed/
├── manage.py
├── requirements.txt
├── README.md
├── raseed/              # Main project directory
│   ├── __init__.py
│   ├── settings.py      # Django settings
│   ├── urls.py          # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── invoices/            # Main application
│   ├── models.py        # Database models
│   ├── views.py         # View functions
│   ├── forms.py         # Django forms
│   ├── urls.py          # App URL configuration
│   ├── admin.py         # Django admin configuration
│   ├── serializers.py   # DRF serializers
│   ├── api_views.py     # API view sets
│   └── api_urls.py      # API URL configuration
├── templates/           # HTML templates
│   ├── base.html
│   └── invoices/
│       ├── dashboard.html
│       ├── client_*.html
│       ├── item_*.html
│       └── invoice_*.html
└── static/              # Static files (CSS, JS, images)
```

## Database Models

### Client
- User (ForeignKey)
- Name, Email, Phone, Address, Company Name
- Created/Updated timestamps

### Item
- User (ForeignKey)
- Name, Description, Unit Price
- Created/Updated timestamps

### Invoice
- User (ForeignKey)
- Client (ForeignKey)
- Invoice Number (auto-generated)
- Date, Due Date
- Tax Rate, Subtotal, Tax Amount, Total Amount
- Status (Paid/Unpaid/Overdue)
- Notes
- Created/Updated timestamps

### InvoiceItem
- Invoice (ForeignKey)
- Item (ForeignKey)
- Quantity, Unit Price, Total

## Configuration

### Email Settings

For production, update `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'
DEFAULT_FROM_EMAIL = 'your-email@gmail.com'
```

### Database (PostgreSQL)

For production, update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'raseed_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## Skills Demonstrated

This project showcases:

- **Backend Engineering**: Robust Django architecture with proper separation of concerns
- **RESTful API Design**: Complete REST API with proper HTTP methods and status codes
- **Authentication & Authorization**: JWT-based API authentication and session-based web auth
- **Database Design**: Well-structured models with relationships and constraints
- **PDF Generation**: Professional invoice generation using WeasyPrint
- **Email Automation**: Automated email sending with PDF attachments
- **Form Handling**: Django forms with validation
- **Template System**: Reusable templates with inheritance
- **Security**: CSRF protection, authentication requirements, user data isolation

## License

This project is open source and available for portfolio use.

## Author

Created as a portfolio project to demonstrate Django backend engineering skills.

## Acknowledgments

- Django Framework
- Django REST Framework
- WeasyPrint for PDF generation
- Bootstrap for UI components