# 🔐 Role-Based Access Control (RBAC) System

A production-ready **Role-Based Access Control (RBAC)** API built using **Django** and **Django REST Framework (DRF)**.

This system allows you to manage users, roles, and permissions efficiently, and verify access rights dynamically using API endpoints.

---

## 🚀 Features

* 👤 Custom User Model
* 🎭 Role Management
* 🔑 Permission Management (CRUD)
* 🔗 Assign Roles to Users
* 🔐 JWT Authentication (Login / Token आधारित access)
* ✅ Permission Check API (Verify access control)
* 📄 Swagger API Documentation (Interactive testing)
* 🛠️ Admin Panel Support (Superuser enabled)

---

## 🧱 Tech Stack

* **Backend:** Django 6.x
* **API Framework:** Django REST Framework (DRF)
* **Authentication:** JWT (SimpleJWT)
* **Database:** PostgreSQL
* **API Docs:** drf-spectacular (Swagger UI)

---

## 🗄️ Database Design

### 🔑 Permission Model

* Represents atomic actions (e.g. `can_delete_user`)
* Fields:

  * `name`
  * `codename`
  * `description`

### 🎭 Role Model

* A collection of permissions
* Relationship:

  * `Role → Permissions` → Many-to-Many

### 👤 User Model

* Custom user model (`accounts.User`)
* Relationship:

  * `User → Roles` → (likely Many-to-Many or FK based on your implementation)

---

## 🔗 Core Relationships

User → Role → Permission

```
User
  └── Roles (Many-to-Many)
          └── Permissions (Many-to-Many)
```

---

## 📡 API Endpoints (Sample)

### 🔐 Authentication

* `POST /api/auth/login/` → Get JWT token

### 👤 Users

* `GET /api/users/`
* `POST /api/users/`
* Assign roles to users

### 🎭 Roles

* `GET /api/roles/`
* `POST /api/roles/`
* Assign permissions to roles

### 🔑 Permissions

* `GET /api/permissions/`
* `POST /api/permissions/`
* `PUT /api/permissions/{id}/`
* `DELETE /api/permissions/{id}/`

### ✅ Permission Check

* `POST /api/check-permission/`

#### Example Request:

```json
{
  "user_id": 1,
  "permission_codename": "can_delete_user"
}
```

#### Example Response:

```json
{
  "has_permission": true
}
```

---

## 🔐 Authentication

This project uses **JWT Bearer Token Authentication**.

### Steps:

1. Call login API:

```
POST /api/auth/login/
```

2. Copy access token from response

3. Use in headers:

```
Authorization: Bearer <your_token>
```

---

## 📄 API Documentation (Swagger)

Interactive API docs available at:

```
/api/schema/swagger-ui/
```

Features:

* Try API directly from browser
* JWT authentication support
* Organized endpoints

---

## ⚙️ Setup Instructions

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd rbac-project
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Linux / Mac
venv\Scripts\activate      # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Database (PostgreSQL)

Update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'rbac_db',
        'USER': 'postgres',
        'PASSWORD': 'root',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 5. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Superuser

```bash
python manage.py createsuperuser
```

### 7. Run Server

```bash
python manage.py runserver
```

---

## 🧪 Testing

* Tested using **Swagger UI**
* All endpoints verified manually
* JWT authentication flow validated

---

## 📁 Project Structure

```
RBAC/
├── accounts/        # Custom user model
├── roles/           # Role management
├── permissions/     # Permission model & CRUD
├── api/             # API views & endpoints
├── manage.py
```

---

## 🧠 Key Highlights

* Clean and scalable RBAC design
* Decoupled Permission system
* Flexible Role assignment
* Production-ready JWT authentication
* Well-documented API using Swagger

---

## 📌 Future Improvements

* Frontend integration (React / Next.js)
* Role hierarchy support
* Caching permission checks
* Unit & integration tests

---

## 👨‍💻 Author

Developed as part of backend system design practice using Django & DRF.

---

## ⭐ If you found this useful

Give this repo a ⭐ on GitHub!
