# Smart Gram Panchayat – Complete Flask + MySQL Project

## Requirements
- Python 3.10+
- MySQL 8+ / compatible MariaDB
- VS Code recommended

## Windows setup
1. ZIP extract karke folder VS Code mein open karein.
2. Terminal mein:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. MySQL Workbench mein `schema.sql` run karein ya:
   ```sql
   CREATE DATABASE smart_gram_panchayat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
4. `.env.example` ko copy karke `.env` banayein. Apna MySQL password set karein:
   ```env
   SECRET_KEY=change-to-a-long-random-secret
   DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost/smart_gram_panchayat?charset=utf8mb4
   ```
5. Run:
   ```bash
   python app.py
   ```
6. Browser: http://127.0.0.1:5000

## Demo admin login
Email: `admin@panchayat.local`
Password: `Admin@12345`

Ye local demo credentials hain. Public deployment se pehle admin password aur SECRET_KEY badlein. Demo account ko internet-facing server par use na karein.

## Main pages
- `/` Home
- `/register`, `/login`
- `/dashboard`
- `/complaints`, `/complaints/new`
- `/projects`, `/facilities`, `/schemes`, `/notices`, `/meetings`
- `/map` (sample map coordinates)
- `/admin` (admin only)
- `/admin/wards`, `/admin/users`, `/admin/budget`
- `/admin/add/facility`, `/admin/add/project`, `/admin/add/scheme`
- `/admin/add/notice`, `/admin/add/meeting`, `/admin/add/survey`, `/admin/add/budget`

## Modules included
Citizen login/register, role-based access (citizen/admin/worker), complaint submission and tracking, admin complaint status updates, ward management, public facilities, development projects, scheme directory, announcements, Gram Sabha meetings, household survey records, budget records, basic map, responsive dashboard.

## Important notes
- First startup creates tables and sample data automatically.
- Demo data must be replaced with verified Panchayat information.
- Complaint photo field accepts a URL; secure local image upload is not included in this starter.
- Map uses a sample coordinate near West Champaran; update it to your Panchayat's verified coordinates.
- This is an academic prototype, not an official government portal. It does not issue certificates, approve benefits, accept payments or access government databases.
- Before real deployment add CSRF protection, password change/reset, HTTPS, rate limiting, secure file uploads, backups, audit logs and privacy review.
- Do not collect Aadhaar, bank details or unnecessary sensitive personal information.
