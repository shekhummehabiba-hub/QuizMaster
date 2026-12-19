# QuizMaster — Adaptive Quiz Platform

A Flask quiz application with student accounts, administrator tools, timed MCQ quizzes, instant results/history and adaptive difficulty.

## 1. Requirements
- Python 3.10+
- VS Code / terminal
- SQLite (default, no separate setup) or MySQL 8+

## 2. Windows setup (PowerShell)
```powershell
cd "quiz_master_fixed"
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m flask --app app init-db
python -m flask --app app create-admin
python app.py
```
Open http://127.0.0.1:5000

Admin default login: `admin@quizmaster.com` / `Admin@12345` (unless changed in `.env`). Change this password before real use.

## 3. MySQL setup (optional)
Create the database in MySQL:
```sql
CREATE DATABASE quizmaster_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```
In `.env`, set `DATABASE_URL`:
```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/quizmaster_db?charset=utf8mb4
```
Then run `python -m flask --app app init-db` and `python -m flask --app app create-admin`.

## 4. Features
- Student registration/login and protected dashboard
- Admin login, category creation, question creation/deletion and result overview
- Four-option MCQs, timer, question navigation, answer review
- Score, correct/wrong count, percentage and pass/fail (40% threshold)
- Result history
- Adaptive difficulty: initial questions start easy; after each submitted answer the student's running accuracy selects easy (<45%), medium (45–74%), or hard (75%+). The quiz question pool is shuffled and uses available difficulty levels.

## Notes
- This is a development/college-project starter, not a production deployment. Add CSRF protection, email verification, password reset, rate limiting and secure production hosting before public deployment.
- The project uses SQLite by default so it can run immediately; it supports MySQL by setting `DATABASE_URL` as shown above.

## 5. Add sample quiz questions
After creating the database, run:
```powershell
python -m flask --app app seed-bank
```
This adds 300 MCQs across 10 MCA/IT subjects (Python, Web Development, DBMS, Data Structures, Operating Systems, Networks, Software Engineering, Java/OOP, Cybersecurity and Data Analytics). Each subject contains easy, medium and hard questions. The command is safe to run again and adds only missing questions. Alternatively, sign in as admin and add your own categories/questions.


## 6. Adaptive question selection
- Each subject contains 30 questions (10 concepts x 3 difficulty levels).
- Every quiz starts with a random easy question; later questions are selected randomly from the level chosen by the student's running accuracy.
- Questions are not repeated in the same attempt. The four options are shuffled per question and the order stays stable if the student goes back or refreshes.
- Set a category's `Questions per quiz` value in the admin panel to control quiz length (up to the available bank size).
