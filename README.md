# TICKET

A full-stack customer support and ticket management platform
designed to centralize customer requests, streamline support
operations and simplify issue resolution.

## Live Application

https://ticket-rcmg.onrender.com

The application is hosted on Render. Initial loading may take
longer after periods of inactivity.

## Overview

Customer support conversations are often scattered across
emails, messaging platforms and spreadsheets.

TICKET provides a centralized environment where customers
can submit support requests, agents can manage conversations,
and administrators can oversee ticket resolution.

The application uses Flask for backend operations, Supabase
for authentication and database access, and PostgreSQL for
persistent data storage.

## Features

### Customer Management

- User registration and authentication
- Customer-specific ticket visibility
- Ticket creation and priority selection
- Support conversations
- Ticket history
- Resolution status tracking

### Support Management

- Centralized ticket dashboard
- Customer communication
- Private internal notes
- Ticket search and filtering
- Priority-based organization
- Ticket status management

### Administration

- Role-based access control
- Customer, agent and administrator roles
- Dashboard statistics
- Support activity management
- Ticket lifecycle management

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, Jinja2 |
| Backend | Python, Flask |
| Database | PostgreSQL |
| Authentication | Supabase Auth |
| Database API | Supabase REST API |
| Production Server | Gunicorn |
| Hosting | Render |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Client Browser] --> B[Flask Application]
    B --> C[Supabase Authentication]
    B --> D[Supabase Data API]
    D --> E[PostgreSQL Database]
    F[Row-Level Security Policies] -.-> E
```

The Flask application handles application logic, user
sessions, server-side rendering and communication with
Supabase services.

Supabase manages authentication and database access.
PostgreSQL stores user profiles, tickets and conversations.

## Database Design

| Table | Purpose |
|---|---|
| ticket_profiles | User profiles and access roles |
| ticket_tickets | Support requests and ticket metadata |
| ticket_messages | Conversations and internal notes |

```mermaid
erDiagram
    TICKET_PROFILES ||--o{ TICKET_TICKETS : creates
    TICKET_PROFILES ||--o{ TICKET_MESSAGES : writes
    TICKET_TICKETS ||--o{ TICKET_MESSAGES : contains
```

## Ticket Management

### Ticket Statuses

| Status | Description |
|---|---|
| Open | Newly submitted request |
| In Progress | Request under investigation |
| Pending | Awaiting further information |
| Resolved | Issue has been addressed |
| Closed | Support request has been finalized |

### Priority Levels

| Priority | Description |
|---|---|
| Low | Non-urgent request |
| Medium | Standard support request |
| High | Important issue requiring attention |
| Critical | Urgent issue requiring immediate attention |

## Access Control

| Capability | Customer | Agent | Admin |
|---|---|---|---|
| Create tickets | Yes | Yes | Yes |
| View own tickets | Yes | Yes | Yes |
| View all tickets | No | Yes | Yes |
| Reply to accessible tickets | Yes | Yes | Yes |
| Add internal notes | No | Yes | Yes |
| Update ticket status | No | Yes | Yes |

## Security

The application incorporates several security mechanisms:

- Supabase-based user authentication
- Role-based access control
- PostgreSQL row-level security policies
- Restricted access to internal support notes
- Environment-based configuration
- Private application secret
- HTTPS through the hosting provider

These mechanisms form the initial security architecture.
A comprehensive production security audit is still pending.

## Project Structure

```text
TICKET/
├── app.py
├── templates/
│   └── index.html
├── schema.sql
├── requirements.txt
├── render.yaml
├── .env.example
├── .gitignore
└── README.md
```

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/ABHINAND-KAVUNGAL/TICKET.git
cd TICKET
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the database

Create a Supabase project and execute the included
schema.sql file using the Supabase SQL Editor.

### 5. Configure environment variables

```bash
export SUPABASE_URL="your-project-url"
export SUPABASE_KEY="your-publishable-key"
export SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
```

Never commit private credentials or application secrets
to version control.

### 6. Run the application

```bash
python3 -m flask --app app run --port 5001
```

Open the following address in your browser:

http://127.0.0.1:5001

## Production Deployment

The application is deployed on Render using Gunicorn
as the production WSGI server.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
gunicorn app:app
```

Database and authentication services are hosted on Supabase.

## Engineering Objectives

- Maintain a lightweight application architecture.
- Separate application logic from database infrastructure.
- Implement persistent data storage.
- Restrict access based on user permissions.
- Provide a straightforward support workflow.
- Minimize unnecessary infrastructure dependencies.
- Maintain compatibility with desktop and mobile browsers.

## Future Development

- Automated ticket assignment
- Email notifications
- Service-level agreement monitoring
- Customer satisfaction ratings
- File attachments
- Advanced analytics and reporting
- Multi-organization support
- Knowledge base integration
- Automated testing
- Comprehensive security auditing

## Current Status

The application is deployed publicly as a functional MVP.
Core authentication, ticket creation, support conversations
and status management have been tested locally.

Further production testing, security validation and
feature development remain ongoing.

## Author

Abhinand Kavungal

https://github.com/ABHINAND-KAVUNGAL
