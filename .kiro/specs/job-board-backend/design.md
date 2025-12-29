# Design Document: Job Board Backend API

## Overview

This design document outlines the architecture and implementation details for a Job Board Backend API built with Django 5.x and Django REST Framework. The system implements a role-based access control model with two primary user types (Employers and Candidates), supporting job posting, application management, and resume handling.

The API follows RESTful principles, uses JWT for stateless authentication, and provides interactive documentation via Swagger UI.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Applications                       │
│              (Web Frontend, Mobile Apps, API Consumers)          │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Django Application                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │   Swagger   │  │    JWT      │  │    DRF ViewSets &       │  │
│  │   (drf-yasg)│  │  (SimpleJWT)│  │    Serializers          │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    Django ORM Models                         ││
│  │  User | Company | Job | Application                          ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                         PostgreSQL Database                      │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    File Storage (Local/Cloud)                    │
│                         (Resume Files)                           │
└─────────────────────────────────────────────────────────────────┘
```

### Django Project Structure

```
jobboard/
├── manage.py
├── requirements.txt
├── jobboard/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/
│   ├── __init__.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── permissions.py
│   └── tests/
├── companies/
│   ├── __init__.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── tests/
├── jobs/
│   ├── __init__.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── filters.py
│   └── tests/
└── applications/
    ├── __init__.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    └── tests/
```

## Components and Interfaces

### Authentication Component (accounts app)

#### Custom User Model

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        EMPLOYER = 'employer', 'Employer'
        CANDIDATE = 'candidate', 'Candidate'
    
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'role']
```

#### Authentication Endpoints

| Endpoint | Method | Description | Auth Required |
|----------|--------|-------------|---------------|
| `/api/auth/register/` | POST | User registration | No |
| `/api/auth/token/` | POST | Obtain JWT tokens | No |
| `/api/auth/token/refresh/` | POST | Refresh access token | No |
| `/api/auth/me/` | GET | Get current user profile | Yes |

#### Registration Serializer

```python
class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['email', 'username', 'password', 'password_confirm', 'role']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match"})
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        return User.objects.create_user(**validated_data)
```

### Company Component (companies app)

#### Company Model

```python
class Company(models.Model):
    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company')
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(blank=True)
    website = models.URLField(blank=True)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'companies'
```

#### Company Endpoints

| Endpoint | Method | Description | Auth Required | Role |
|----------|--------|-------------|---------------|------|
| `/api/companies/` | GET | List all companies | No | Any |
| `/api/companies/` | POST | Create company | Yes | Employer |
| `/api/companies/{id}/` | GET | Get company details | No | Any |
| `/api/companies/{id}/` | PUT/PATCH | Update company | Yes | Owner |
| `/api/companies/{id}/` | DELETE | Delete company | Yes | Owner |
| `/api/companies/my-company/` | GET | Get current user's company | Yes | Employer |

### Job Component (jobs app)

#### Job Model

```python
class Job(models.Model):
    class JobType(models.TextChoices):
        FULL_TIME = 'full_time', 'Full Time'
        PART_TIME = 'part_time', 'Part Time'
        CONTRACT = 'contract', 'Contract'
        REMOTE = 'remote', 'Remote'
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='jobs')
    title = models.CharField(max_length=255)
    description = models.TextField()
    requirements = models.TextField()
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    location = models.CharField(max_length=255)
    job_type = models.CharField(max_length=20, choices=JobType.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
```

#### Job Endpoints

| Endpoint | Method | Description | Auth Required | Role |
|----------|--------|-------------|---------------|------|
| `/api/jobs/` | GET | List jobs (with filters) | No | Any |
| `/api/jobs/` | POST | Create job | Yes | Employer |
| `/api/jobs/{id}/` | GET | Get job details | No | Any |
| `/api/jobs/{id}/` | PUT/PATCH | Update job | Yes | Owner |
| `/api/jobs/{id}/` | DELETE | Delete job | Yes | Owner |
| `/api/jobs/{id}/applications/` | GET | List job applications | Yes | Owner |

#### Job Filter

```python
from django_filters import rest_framework as filters

class JobFilter(filters.FilterSet):
    title = filters.CharFilter(lookup_expr='icontains')
    location = filters.CharFilter(lookup_expr='icontains')
    job_type = filters.ChoiceFilter(choices=Job.JobType.choices)
    salary_min = filters.NumberFilter(field_name='salary_min', lookup_expr='gte')
    salary_max = filters.NumberFilter(field_name='salary_max', lookup_expr='lte')
    company = filters.NumberFilter(field_name='company__id')
    
    class Meta:
        model = Job
        fields = ['title', 'location', 'job_type', 'salary_min', 'salary_max', 'company']
```

### Application Component (applications app)

#### Application Model

```python
class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = 'applied', 'Applied'
        REVIEWING = 'reviewing', 'Reviewing'
        INTERVIEW = 'interview', 'Interview'
        ACCEPTED = 'accepted', 'Accepted'
        REJECTED = 'rejected', 'Rejected'
    
    # Valid status transitions
    VALID_TRANSITIONS = {
        'applied': ['reviewing', 'rejected'],
        'reviewing': ['interview', 'rejected'],
        'interview': ['accepted', 'rejected'],
        'accepted': [],
        'rejected': [],
    }
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['job', 'candidate']
        ordering = ['-applied_at']
    
    def can_transition_to(self, new_status):
        return new_status in self.VALID_TRANSITIONS.get(self.status, [])
```

#### Application Endpoints

| Endpoint | Method | Description | Auth Required | Role |
|----------|--------|-------------|---------------|------|
| `/api/applications/` | GET | List user's applications | Yes | Candidate |
| `/api/applications/` | POST | Submit application | Yes | Candidate |
| `/api/applications/{id}/` | GET | Get application details | Yes | Owner/Employer |
| `/api/applications/{id}/` | PATCH | Update application status | Yes | Employer |

#### Resume Validation

```python
def validate_resume(file):
    allowed_types = ['application/pdf', 
                     'application/msword',
                     'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    max_size = 5 * 1024 * 1024  # 5MB
    
    if file.content_type not in allowed_types:
        raise ValidationError("Only PDF, DOC, and DOCX files are allowed")
    if file.size > max_size:
        raise ValidationError("File size must be under 5MB")
```

### Permission Classes

```python
from rest_framework.permissions import BasePermission

class IsEmployer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'employer'

class IsCandidate(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'candidate'

class IsCompanyOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'owner'):
            return obj.owner == request.user
        if hasattr(obj, 'company'):
            return obj.company.owner == request.user
        return False

class IsApplicationOwnerOrJobOwner(BasePermission):
    def has_object_permission(self, request, view, obj):
        # Candidate can view their own application
        if obj.candidate == request.user:
            return True
        # Employer can view/update applications for their jobs
        if obj.job.company.owner == request.user:
            return True
        return False
```

## Data Models

### Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o| Company : owns
    User ||--o{ Application : submits
    Company ||--o{ Job : posts
    Job ||--o{ Application : receives
    
    User {
        int id PK
        string email UK
        string username
        string password
        string role
        datetime date_joined
        boolean is_active
    }
    
    Company {
        int id PK
        int owner_id FK
        string name UK
        text description
        string website
        string logo
        datetime created_at
        datetime updated_at
    }
    
    Job {
        int id PK
        int company_id FK
        string title
        text description
        text requirements
        decimal salary_min
        decimal salary_max
        string location
        string job_type
        boolean is_active
        datetime created_at
        datetime updated_at
    }
    
    Application {
        int id PK
        int job_id FK
        int candidate_id FK
        string resume
        text cover_letter
        string status
        datetime applied_at
        datetime updated_at
    }
```

### Database Indexes

```python
# Recommended indexes for query optimization
class Job(models.Model):
    # ... fields ...
    class Meta:
        indexes = [
            models.Index(fields=['job_type']),
            models.Index(fields=['location']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_active', 'created_at']),
        ]

class Application(models.Model):
    # ... fields ...
    class Meta:
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['applied_at']),
        ]
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: User Registration Role Assignment
*For any* valid registration data with a specified role (Employer or Candidate), creating a user SHALL result in a user object with that exact role assigned.
**Validates: Requirements 1.1**

### Property 2: Registration Validation Errors
*For any* registration request with invalid data (missing required fields, invalid email format, password too short), the system SHALL return a 400 response with field-specific error messages.
**Validates: Requirements 1.2**

### Property 3: JWT Token Generation
*For any* valid user credentials (correct email and password), authenticating SHALL return both an access token and a refresh token that are valid JWT strings.
**Validates: Requirements 1.4**

### Property 4: Authentication Error Opacity
*For any* invalid credentials (wrong email, wrong password, or both), the authentication error message SHALL be identical regardless of which field is incorrect.
**Validates: Requirements 1.5**

### Property 5: Token Refresh
*For any* valid refresh token, requesting a new access token SHALL return a valid access token without requiring re-authentication.
**Validates: Requirements 1.6**

### Property 6: Company-Employer Association
*For any* company created by an authenticated Employer, the company's owner field SHALL reference that Employer.
**Validates: Requirements 2.1**

### Property 7: One Company Per Employer
*For any* Employer who already owns a company, attempting to create another company SHALL be rejected with an appropriate error.
**Validates: Requirements 2.2**

### Property 8: Company Update Persistence
*For any* valid company update by the owner, retrieving the company afterwards SHALL return the updated values.
**Validates: Requirements 2.3**

### Property 9: Company Name Uniqueness
*For any* two companies in the system, their names SHALL be different (case-insensitive comparison).
**Validates: Requirements 2.6**

### Property 10: Role-Based Permission Enforcement
*For any* Candidate user attempting to create, update, or delete a Company or Job, the system SHALL return a 403 Forbidden response.
**Validates: Requirements 2.4, 3.6, 5.3**

### Property 11: Job-Company Association
*For any* job created by an Employer with a company, the job's company field SHALL reference that Employer's company.
**Validates: Requirements 3.1**

### Property 12: Job Update Persistence
*For any* valid job update by the job's company owner, retrieving the job afterwards SHALL return the updated values.
**Validates: Requirements 3.3**

### Property 13: Ownership Permission Enforcement
*For any* Employer attempting to update or delete a Job or Application belonging to another Employer's company, the system SHALL return a 403 Forbidden response.
**Validates: Requirements 3.4, 6.4**

### Property 14: Job Deletion Cascade
*For any* job with associated applications, deleting the job SHALL also delete all its applications.
**Validates: Requirements 3.5**

### Property 15: Timestamp Recording
*For any* created or updated model instance (Job, Application, Company), the appropriate timestamp fields (created_at, updated_at, applied_at) SHALL be set to the current time.
**Validates: Requirements 3.7, 5.6, 6.6**

### Property 16: Job List Pagination
*For any* job list request, the response SHALL include pagination metadata (count, next, previous) and limit results to the configured page size.
**Validates: Requirements 4.1**

### Property 17: Job Filter Correctness
*For any* job filter query (by title, location, job_type, salary range, or company), all returned jobs SHALL match the specified filter criteria.
**Validates: Requirements 4.2, 4.3, 4.4, 4.5, 4.6, 4.7**

### Property 18: Job Ordering
*For any* job list request with an ordering parameter, the returned jobs SHALL be sorted according to that parameter.
**Validates: Requirements 4.8**

### Property 19: Application Initial Status
*For any* newly created application, the status field SHALL be set to 'APPLIED'.
**Validates: Requirements 5.1**

### Property 20: Duplicate Application Prevention
*For any* Candidate who has already applied to a Job, attempting to apply again SHALL be rejected with an appropriate error.
**Validates: Requirements 5.2**

### Property 21: Resume File Type Validation
*For any* resume upload with a file type other than PDF, DOC, or DOCX, the system SHALL reject the upload with a validation error.
**Validates: Requirements 5.4**

### Property 22: Application Status Transition Validity
*For any* application status update, the transition SHALL only succeed if it follows the valid workflow: APPLIED → REVIEWING → INTERVIEW → ACCEPTED/REJECTED. Invalid transitions SHALL be rejected with an error listing valid options.
**Validates: Requirements 6.2, 6.3**

### Property 23: Candidate Application Listing
*For any* Candidate requesting their applications, the response SHALL include all and only their own applications, each with job details, company name, application date, and current status.
**Validates: Requirements 7.1, 7.2, 6.5**

### Property 24: Application Status Filter
*For any* application list filtered by status, all returned applications SHALL have the specified status.
**Validates: Requirements 7.3**

### Property 25: Application Default Ordering
*For any* application list request without explicit ordering, applications SHALL be ordered by submission date descending (most recent first).
**Validates: Requirements 7.4**

### Property 26: Employer Dashboard Content
*For any* Employer requesting their dashboard, the response SHALL include their company information and all job postings belonging to that company.
**Validates: Requirements 8.1**

### Property 27: Job Application Count Aggregation
*For any* job detail request by the job's owner, the response SHALL include accurate counts of applications grouped by status.
**Validates: Requirements 8.2**

### Property 28: Applicant Listing Completeness
*For any* applicant list for a job, each entry SHALL include candidate details, resume download link, and application status.
**Validates: Requirements 8.3**

### Property 29: HTTP Status Code Correctness
*For any* API error response, the HTTP status code SHALL match the error type: 400 for validation errors, 401 for authentication errors, 403 for permission errors, 404 for not found errors.
**Validates: Requirements 10.1, 10.2, 10.3, 10.4**

### Property 30: Error Response Format Consistency
*For any* error response across all endpoints, the response body SHALL follow a consistent JSON structure with 'detail' or 'errors' fields.
**Validates: Requirements 10.5**

### Property 31: Resume Storage
*For any* successfully uploaded resume, the file SHALL be retrievable from the configured storage location.
**Validates: Requirements 11.2**

### Property 32: Password Exclusion from Serialization
*For any* User serialization (in any API response), the password hash SHALL never be included in the output.
**Validates: Requirements 11.3**

### Property 33: Serialization Round-Trip
*For any* model instance (User, Company, Job, Application), serializing to JSON and deserializing back SHALL produce an equivalent object (excluding write-only fields like password).
**Validates: Requirements 11.4**

## Error Handling

### Error Response Format

All API errors follow a consistent JSON structure:

```python
# Validation Error (400)
{
    "errors": {
        "field_name": ["Error message 1", "Error message 2"],
        "another_field": ["Error message"]
    }
}

# Authentication Error (401)
{
    "detail": "Authentication credentials were not provided."
}

# Permission Error (403)
{
    "detail": "You do not have permission to perform this action."
}

# Not Found Error (404)
{
    "detail": "Not found."
}
```

### Custom Exception Handler

```python
from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    
    if response is not None:
        if isinstance(exc, ValidationError):
            response.data = {'errors': response.data}
    
    return response
```

### Application Status Transition Errors

```python
class InvalidStatusTransitionError(APIException):
    status_code = 400
    default_detail = 'Invalid status transition'
    
    def __init__(self, current_status, attempted_status, valid_transitions):
        detail = f"Cannot transition from '{current_status}' to '{attempted_status}'. "
        detail += f"Valid transitions: {', '.join(valid_transitions) or 'none'}"
        super().__init__(detail=detail)
```

## Testing Strategy

### Testing Framework

- **Unit Tests**: Django's built-in `TestCase` with `APITestCase` from DRF
- **Property-Based Tests**: `hypothesis` library for Python
- **Test Runner**: `pytest` with `pytest-django`

### Test Configuration

```python
# pytest.ini
[pytest]
DJANGO_SETTINGS_MODULE = jobboard.settings
python_files = tests.py test_*.py *_tests.py
addopts = --reuse-db

# conftest.py
import pytest
from hypothesis import settings

settings.register_profile("ci", max_examples=100)
settings.register_profile("dev", max_examples=20)
settings.load_profile("dev")
```

### Property-Based Testing Approach

Each correctness property will be implemented as a property-based test using Hypothesis:

```python
from hypothesis import given, strategies as st
from hypothesis.extra.django import from_model

# Example: Property 17 - Job Filter Correctness
@given(
    title_filter=st.text(min_size=1, max_size=50),
    jobs=st.lists(from_model(Job), min_size=1, max_size=10)
)
def test_job_filter_returns_matching_results(title_filter, jobs):
    """
    Feature: job-board-backend, Property 17: Job Filter Correctness
    For any job filter query, all returned jobs SHALL match the filter criteria.
    """
    # Setup jobs in database
    for job in jobs:
        job.save()
    
    # Apply filter
    response = client.get(f'/api/jobs/?title={title_filter}')
    
    # Verify all results match filter
    for job in response.data['results']:
        assert title_filter.lower() in job['title'].lower()
```

### Unit Test Categories

1. **Model Tests**: Validate model constraints, methods, and relationships
2. **Serializer Tests**: Validate serialization/deserialization logic
3. **View Tests**: Validate endpoint behavior, permissions, and responses
4. **Integration Tests**: Validate end-to-end workflows

### Test Data Generators

```python
from hypothesis import strategies as st

# User registration data generator
user_registration_strategy = st.fixed_dictionaries({
    'email': st.emails(),
    'username': st.text(min_size=3, max_size=30, alphabet=st.characters(whitelist_categories=('L', 'N'))),
    'password': st.text(min_size=8, max_size=50),
    'role': st.sampled_from(['employer', 'candidate'])
})

# Job data generator
job_strategy = st.fixed_dictionaries({
    'title': st.text(min_size=5, max_size=100),
    'description': st.text(min_size=20, max_size=5000),
    'requirements': st.text(min_size=10, max_size=2000),
    'salary_min': st.decimals(min_value=0, max_value=500000, places=2),
    'salary_max': st.decimals(min_value=0, max_value=1000000, places=2),
    'location': st.text(min_size=2, max_size=100),
    'job_type': st.sampled_from(['full_time', 'part_time', 'contract', 'remote'])
})

# Application status transition generator
valid_transitions = {
    'applied': ['reviewing', 'rejected'],
    'reviewing': ['interview', 'rejected'],
    'interview': ['accepted', 'rejected'],
}

status_transition_strategy = st.sampled_from([
    (current, next_status)
    for current, valid in valid_transitions.items()
    for next_status in valid
])
```

### Coverage Requirements

- Minimum 80% code coverage
- 100% coverage on permission classes
- 100% coverage on status transition logic
- All 33 correctness properties must have corresponding property tests
