# Requirements Document

## Introduction

This document defines the requirements for a Job Board Backend API built with Django and Django REST Framework. The system supports two user roles (Employers and Candidates), enabling job posting, company management, job applications with resume uploads, and application status tracking. The API will be documented using Swagger/drf-yasg.

## Glossary

- **System**: The Job Board Backend API application
- **User**: Any registered account in the system (either Employer or Candidate)
- **Employer**: A user role that can create companies and post jobs
- **Candidate**: A user role that can browse jobs and submit applications
- **Company**: An organization profile created by an Employer
- **Job**: A job posting created by an Employer, associated with a Company
- **Application**: A job application submitted by a Candidate, including resume
- **Application_Status**: The workflow state of an application (APPLIED → REVIEWING → INTERVIEW → ACCEPTED/REJECTED)
- **Resume**: A file uploaded by a Candidate as part of a job application
- **JWT_Token**: JSON Web Token used for authentication

## Requirements

### Requirement 1: User Registration and Authentication

**User Story:** As a user, I want to register and authenticate with the system, so that I can access role-specific features.

#### Acceptance Criteria

1. WHEN a user submits registration data with email, password, and role (Employer/Candidate), THE System SHALL create a new user account with the specified role
2. WHEN a user submits invalid registration data, THE System SHALL return validation errors with specific field messages
3. WHEN a user attempts to register with an existing email, THE System SHALL reject the registration and return an appropriate error
4. WHEN a user submits valid credentials to the login endpoint, THE System SHALL return JWT access and refresh tokens
5. WHEN a user submits invalid credentials, THE System SHALL return an authentication error without revealing which field is incorrect
6. WHEN a user submits a valid refresh token, THE System SHALL return a new access token
7. WHEN a user submits an expired or invalid refresh token, THE System SHALL return an authentication error

### Requirement 2: Company Management

**User Story:** As an Employer, I want to manage my company profile, so that I can present my organization to potential candidates.

#### Acceptance Criteria

1. WHEN an authenticated Employer creates a company with name, description, website, and logo, THE System SHALL create the company and associate it with the Employer
2. WHEN an Employer attempts to create a second company, THE System SHALL reject the request (one company per Employer)
3. WHEN an Employer updates their company profile, THE System SHALL persist the changes
4. WHEN a Candidate attempts to create or modify a company, THE System SHALL deny the request with a permission error
5. WHEN any authenticated user requests company details, THE System SHALL return the company information
6. THE System SHALL validate that company name is unique across all companies

### Requirement 3: Job Posting Management

**User Story:** As an Employer, I want to create and manage job postings, so that I can attract qualified candidates.

#### Acceptance Criteria

1. WHEN an Employer creates a job with title, description, requirements, salary_range, location, and job_type, THE System SHALL create the job associated with the Employer's company
2. WHEN an Employer without a company attempts to create a job, THE System SHALL reject the request with an appropriate error
3. WHEN an Employer updates their own job posting, THE System SHALL persist the changes
4. WHEN an Employer attempts to update another Employer's job, THE System SHALL deny the request
5. WHEN an Employer deletes their own job posting, THE System SHALL remove the job and all associated applications
6. WHEN a Candidate attempts to create, update, or delete a job, THE System SHALL deny the request with a permission error
7. THE System SHALL store job creation and modification timestamps

### Requirement 4: Job Search and Filtering

**User Story:** As a Candidate, I want to search and filter job listings, so that I can find relevant opportunities.

#### Acceptance Criteria

1. WHEN a user requests the job list, THE System SHALL return paginated results
2. WHEN a user filters jobs by title keyword, THE System SHALL return jobs with matching titles (case-insensitive partial match)
3. WHEN a user filters jobs by location, THE System SHALL return jobs in the specified location
4. WHEN a user filters jobs by job_type (full-time, part-time, contract, remote), THE System SHALL return matching jobs
5. WHEN a user filters jobs by salary range, THE System SHALL return jobs within the specified range
6. WHEN a user filters jobs by company, THE System SHALL return jobs from that company
7. WHEN multiple filters are applied, THE System SHALL return jobs matching all criteria (AND logic)
8. THE System SHALL support ordering results by date posted, salary, or title

### Requirement 5: Job Application Submission

**User Story:** As a Candidate, I want to apply for jobs with my resume, so that I can be considered for positions.

#### Acceptance Criteria

1. WHEN a Candidate submits an application with resume file and optional cover letter, THE System SHALL create the application with status APPLIED
2. WHEN a Candidate attempts to apply to the same job twice, THE System SHALL reject the duplicate application
3. WHEN an Employer attempts to submit a job application, THE System SHALL deny the request
4. WHEN a Candidate uploads a resume, THE System SHALL validate the file type (PDF, DOC, DOCX only)
5. WHEN a Candidate uploads a resume exceeding the size limit, THE System SHALL reject the upload with an error
6. THE System SHALL store the application submission timestamp
7. WHEN an unauthenticated user attempts to apply, THE System SHALL return an authentication error

### Requirement 6: Application Status Tracking

**User Story:** As an Employer, I want to track and update application statuses, so that I can manage my hiring pipeline.

#### Acceptance Criteria

1. WHEN an Employer views applications for their job, THE System SHALL return all applications with current status
2. WHEN an Employer updates an application status, THE System SHALL validate the transition follows the workflow (APPLIED → REVIEWING → INTERVIEW → ACCEPTED/REJECTED)
3. IF an Employer attempts an invalid status transition, THEN THE System SHALL reject the update with an error explaining valid transitions
4. WHEN an Employer attempts to view or update applications for another Employer's job, THE System SHALL deny the request
5. WHEN a Candidate views their applications, THE System SHALL return their applications with current statuses
6. THE System SHALL record status change timestamps for audit purposes

### Requirement 7: Candidate Dashboard

**User Story:** As a Candidate, I want to view my application history, so that I can track my job search progress.

#### Acceptance Criteria

1. WHEN a Candidate requests their dashboard, THE System SHALL return a list of all their applications
2. WHEN a Candidate views their applications, THE System SHALL include job details, company name, application date, and current status
3. WHEN a Candidate filters their applications by status, THE System SHALL return matching applications
4. THE System SHALL order applications by submission date (most recent first) by default

### Requirement 8: Employer Dashboard

**User Story:** As an Employer, I want to view my job postings and applicants, so that I can manage my recruitment activities.

#### Acceptance Criteria

1. WHEN an Employer requests their dashboard, THE System SHALL return their company info and all job postings
2. WHEN an Employer views a specific job, THE System SHALL include the count of applications by status
3. WHEN an Employer views applicants for a job, THE System SHALL return candidate details, resume links, and application status
4. THE System SHALL support filtering applicants by application status

### Requirement 9: API Documentation

**User Story:** As a developer, I want interactive API documentation, so that I can understand and test the API endpoints.

#### Acceptance Criteria

1. THE System SHALL expose Swagger UI at a documented endpoint
2. THE System SHALL document all endpoints with request/response schemas
3. THE System SHALL support JWT authentication in Swagger UI for testing protected endpoints
4. THE System SHALL group endpoints by resource (users, companies, jobs, applications)

### Requirement 10: Error Handling and Validation

**User Story:** As an API consumer, I want consistent error responses, so that I can handle errors appropriately.

#### Acceptance Criteria

1. WHEN a validation error occurs, THE System SHALL return a 400 status with field-specific error messages
2. WHEN an authentication error occurs, THE System SHALL return a 401 status
3. WHEN a permission error occurs, THE System SHALL return a 403 status
4. WHEN a resource is not found, THE System SHALL return a 404 status
5. THE System SHALL use consistent error response format across all endpoints
6. THE System SHALL not expose sensitive information in error messages

### Requirement 11: Data Persistence

**User Story:** As a system administrator, I want data to be reliably stored, so that information is not lost.

#### Acceptance Criteria

1. THE System SHALL persist all data to PostgreSQL database
2. THE System SHALL store uploaded resumes in the configured file storage location
3. WHEN serializing User objects, THE System SHALL exclude password hashes from responses
4. FOR ALL model instances, serializing then deserializing SHALL produce equivalent data (round-trip property)
