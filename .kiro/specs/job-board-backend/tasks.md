# Implementation Plan: Job Board Backend API

## Overview

This implementation plan breaks down the Job Board Backend API into discrete, incremental coding tasks. Each task builds on previous work, ensuring no orphaned code. The plan follows a bottom-up approach: models → serializers → views → tests.

## Tasks

- [ ] 1. Project Setup and Configuration
  - [ ] 1.1 Initialize Django project with required dependencies
    - Create Django project `jobboard` and configure `settings.py`
    - Install: `djangorestframework`, `djangorestframework-simplejwt`, `django-filter`, `drf-yasg`, `psycopg2-binary`, `hypothesis`, `pytest-django`
    - Configure PostgreSQL database connection
    - Configure JWT settings in `SIMPLE_JWT`
    - Configure REST_FRAMEWORK default settings
    - _Requirements: 1.4, 1.6, 9.1_

  - [ ] 1.2 Configure Swagger/drf-yasg
    - Add `drf_yasg` to INSTALLED_APPS
    - Create schema view with JWT security definition
    - Add Swagger UI and ReDoc URLs
    - _Requirements: 9.1, 9.3_

- [ ] 2. Accounts App - User Authentication
  - [ ] 2.1 Create custom User model
    - Create `accounts` app
    - Define `User` model extending `AbstractUser` with `email` as USERNAME_FIELD and `role` field
    - Set `AUTH_USER_MODEL` in settings
    - Create and run migrations
    - _Requirements: 1.1_

  - [ ] 2.2 Create user serializers
    - Create `UserRegistrationSerializer` with password validation
    - Create `UserSerializer` for profile responses (exclude password)
    - Create `UserLoginSerializer` for token responses
    - _Requirements: 1.1, 1.2, 11.3_

  - [ ] 2.3 Create authentication views and URLs
    - Create `RegisterView` using `CreateAPIView`
    - Create `UserProfileView` for `/api/auth/me/`
    - Configure JWT token URLs (obtain, refresh)
    - Wire up URLs in `accounts/urls.py` and include in main `urls.py`
    - _Requirements: 1.1, 1.4, 1.6_

  - [ ]* 2.4 Write property tests for user registration
    - **Property 1: User Registration Role Assignment**
    - **Property 2: Registration Validation Errors**
    - **Validates: Requirements 1.1, 1.2**

  - [ ]* 2.5 Write property tests for authentication
    - **Property 3: JWT Token Generation**
    - **Property 4: Authentication Error Opacity**
    - **Property 5: Token Refresh**
    - **Validates: Requirements 1.4, 1.5, 1.6**

  - [ ]* 2.6 Write property test for password exclusion
    - **Property 32: Password Exclusion from Serialization**
    - **Validates: Requirements 11.3**

- [ ] 3. Checkpoint - User Authentication Complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 4. Companies App - Company Management
  - [ ] 4.1 Create Company model
    - Create `companies` app
    - Define `Company` model with OneToOneField to User, unique name constraint
    - Add timestamps (created_at, updated_at)
    - Create and run migrations
    - _Requirements: 2.1, 2.6_

  - [ ] 4.2 Create company serializers
    - Create `CompanySerializer` with nested owner info
    - Create `CompanyCreateSerializer` for creation (auto-assign owner)
    - _Requirements: 2.1, 2.3_

  - [ ] 4.3 Create permission classes
    - Create `IsEmployer` permission class
    - Create `IsCandidate` permission class
    - Create `IsCompanyOwner` permission class
    - _Requirements: 2.4, 10.3_

  - [ ] 4.4 Create company views and URLs
    - Create `CompanyViewSet` with appropriate permissions
    - Add `my-company` action for current user's company
    - Enforce one-company-per-employer in `perform_create`
    - Wire up URLs with router
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [ ]* 4.5 Write property tests for company management
    - **Property 6: Company-Employer Association**
    - **Property 7: One Company Per Employer**
    - **Property 8: Company Update Persistence**
    - **Property 9: Company Name Uniqueness**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.6**

  - [ ]* 4.6 Write property test for role-based permissions
    - **Property 10: Role-Based Permission Enforcement**
    - **Validates: Requirements 2.4, 3.6, 5.3**

- [ ] 5. Checkpoint - Company Management Complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 6. Jobs App - Job Posting Management
  - [ ] 6.1 Create Job model
    - Create `jobs` app
    - Define `Job` model with ForeignKey to Company
    - Add JobType choices, salary fields, location, timestamps
    - Add database indexes for filtering
    - Create and run migrations
    - _Requirements: 3.1, 3.7_

  - [ ] 6.2 Create job serializers
    - Create `JobSerializer` with nested company info
    - Create `JobCreateSerializer` (auto-assign company from user)
    - Create `JobListSerializer` (lightweight for list views)
    - _Requirements: 3.1, 3.3_

  - [ ] 6.3 Create job filter
    - Create `JobFilter` using django-filter
    - Add filters: title (icontains), location (icontains), job_type, salary_min (gte), salary_max (lte), company
    - _Requirements: 4.2, 4.3, 4.4, 4.5, 4.6, 4.7_

  - [ ] 6.4 Create job views and URLs
    - Create `JobViewSet` with filtering and pagination
    - Add permission checks (IsEmployer for create/update/delete)
    - Add `IsCompanyOwner` for object-level permissions
    - Validate employer has company before job creation
    - Add ordering support
    - Wire up URLs with router
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 4.1, 4.8_

  - [ ]* 6.5 Write property tests for job CRUD
    - **Property 11: Job-Company Association**
    - **Property 12: Job Update Persistence**
    - **Property 15: Timestamp Recording**
    - **Validates: Requirements 3.1, 3.3, 3.7**

  - [ ]* 6.6 Write property tests for job permissions
    - **Property 13: Ownership Permission Enforcement**
    - **Validates: Requirements 3.4, 6.4**

  - [ ]* 6.7 Write property tests for job filtering
    - **Property 16: Job List Pagination**
    - **Property 17: Job Filter Correctness**
    - **Property 18: Job Ordering**
    - **Validates: Requirements 4.1, 4.2-4.7, 4.8**

- [ ] 7. Checkpoint - Job Management Complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 8. Applications App - Job Applications
  - [ ] 8.1 Create Application model
    - Create `applications` app
    - Define `Application` model with ForeignKey to Job and User
    - Add Status choices with VALID_TRANSITIONS dict
    - Add `can_transition_to` method
    - Add unique_together constraint for job+candidate
    - Add resume FileField and cover_letter TextField
    - Create and run migrations
    - _Requirements: 5.1, 5.2, 6.2_

  - [ ] 8.2 Create resume validation
    - Create `validate_resume` function for file type and size
    - Allowed types: PDF, DOC, DOCX
    - Max size: 5MB
    - _Requirements: 5.4, 5.5_

  - [ ] 8.3 Create application serializers
    - Create `ApplicationSerializer` with nested job/candidate info
    - Create `ApplicationCreateSerializer` with resume validation
    - Create `ApplicationStatusUpdateSerializer` with transition validation
    - Create `ApplicationListSerializer` for candidate dashboard
    - _Requirements: 5.1, 6.2, 7.2_

  - [ ] 8.4 Create application permission classes
    - Create `IsApplicationOwnerOrJobOwner` permission
    - _Requirements: 6.4_

  - [ ] 8.5 Create application views and URLs
    - Create `ApplicationViewSet` for candidates
    - Add `perform_create` to set candidate and validate not duplicate
    - Add status update endpoint with transition validation
    - Add filtering by status
    - Create nested route for job applications (employer view)
    - Wire up URLs
    - _Requirements: 5.1, 5.2, 5.7, 6.1, 6.2, 6.3, 6.5_

  - [ ]* 8.6 Write property tests for application creation
    - **Property 19: Application Initial Status**
    - **Property 20: Duplicate Application Prevention**
    - **Property 21: Resume File Type Validation**
    - **Validates: Requirements 5.1, 5.2, 5.4**

  - [ ]* 8.7 Write property tests for status transitions
    - **Property 22: Application Status Transition Validity**
    - **Validates: Requirements 6.2, 6.3**

  - [ ]* 8.8 Write property test for resume storage
    - **Property 31: Resume Storage**
    - **Validates: Requirements 11.2**

- [ ] 9. Checkpoint - Applications Complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 10. Dashboard Endpoints
  - [ ] 10.1 Create candidate dashboard view
    - Add `/api/dashboard/candidate/` endpoint
    - Return all applications with job details, company name, status
    - Support status filtering
    - Default ordering by applied_at descending
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

  - [ ] 10.2 Create employer dashboard view
    - Add `/api/dashboard/employer/` endpoint
    - Return company info and all job postings
    - Include application counts by status for each job
    - _Requirements: 8.1, 8.2_

  - [ ] 10.3 Create job applicants endpoint
    - Add `/api/jobs/{id}/applicants/` endpoint
    - Return candidate details, resume links, application status
    - Support filtering by status
    - _Requirements: 8.3, 8.4_

  - [ ]* 10.4 Write property tests for dashboards
    - **Property 23: Candidate Application Listing**
    - **Property 24: Application Status Filter**
    - **Property 25: Application Default Ordering**
    - **Property 26: Employer Dashboard Content**
    - **Property 27: Job Application Count Aggregation**
    - **Property 28: Applicant Listing Completeness**
    - **Validates: Requirements 7.1-7.4, 8.1-8.4**

- [ ] 11. Checkpoint - Dashboards Complete
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 12. Error Handling and Final Integration
  - [ ] 12.1 Implement custom exception handler
    - Create `custom_exception_handler` function
    - Configure in REST_FRAMEWORK settings
    - Create `InvalidStatusTransitionError` exception
    - _Requirements: 10.1, 10.5_

  - [ ] 12.2 Add job deletion cascade test
    - Verify deleting job removes all applications
    - _Requirements: 3.5_

  - [ ]* 12.3 Write property tests for error handling
    - **Property 14: Job Deletion Cascade**
    - **Property 29: HTTP Status Code Correctness**
    - **Property 30: Error Response Format Consistency**
    - **Validates: Requirements 3.5, 10.1-10.5**

  - [ ]* 12.4 Write serialization round-trip property test
    - **Property 33: Serialization Round-Trip**
    - **Validates: Requirements 11.4**

- [ ] 13. Final Checkpoint
  - Ensure all tests pass, ask the user if questions arise.
  - Verify Swagger documentation is complete
  - Run full test suite with coverage report

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation
- Property tests validate universal correctness properties
- Unit tests validate specific examples and edge cases
- All property tests should run with minimum 100 iterations
