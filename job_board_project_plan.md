**Job Board Backend Project Prompt (Single Developer, with Swagger)**

**Project Overview:**
Build a Job Board backend API using Django and Django REST Framework (DRF). You will be the sole developer. The system will have two main user roles: Employers and Candidates. Employers can create companies and post jobs. Candidates can browse jobs and apply for them. The backend should enforce proper permissions, workflows, and file handling.

**Features to Implement:**
- User registration/login with role selection (Employer / Candidate)
- CRUD for jobs
- Company management (create/update company profile)
- Job filtering, search, and pagination
- Apply to jobs with resume upload
- Application status tracking:
  ```
  APPLIED → REVIEWING → INTERVIEW → ACCEPTED / REJECTED
  ```
- Role-based permissions
- Error handling and validation
- Candidate dashboard (track applied jobs)
- Employer dashboard (view applicants and job postings)

**Technologies & Tools:**
- Python
- Django
- Django REST Framework
- PostgreSQL
- JWT authentication
- File storage for resumes
- Swagger / DRF-YASG for API documentation (interactive API view)



**Development Notes:**
- Run the project locally without Docker, and use Celery, or Redis .
- Document all endpoints and workflows clearly using Swagger.

**Deliverables:**
- Fully functional backend API
- Database schema
- Interactive API documentation (Swagger)
- README with project overview, features, and setup instructions


**Enhancements:**
- Admin panel with Django Admin
- Frontend integration using NextJs 

