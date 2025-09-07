# Campus Event Reporting – Prototype

⚠️ Note: This README is **personally written**. It explains my understanding, my approach, and the steps I followed.  

---

## 1. My Understanding of the Project
This project is about building a simple **Campus Event Reporting System**.  
College staff can create events, students can register, attend, and give feedback.  
The system then generates useful reports like **event popularity, attendance %, student participation, and top active students**.  
The prototype is designed to be simple, functional, and easy to test.  



## 2. How I Set It Up and Ran It
- I used **Python 3.x** and created a virtual environment.  
- Installed dependencies using:
  ```bash
  pip install -r requirements.txt


• The API was available at http://127.0.0.1:8000
• I tested the endpoints using curl commands from docs/TESTING.md and also tried with Postman using docs/postman_collection.json.

3. Decisions and Assumptions I Made
• Used SQLite because it is lightweight and sufficient for a prototype.
• Every event belongs to a college, and a student can only join events from their college.
• Prevented duplicate registrations by making (student_id, event_id) unique.
• Feedback is optional but allowed only once per student per event.
• Attendance can only be marked if a student is registered.
• If this were to scale, it could move to Postgres for production.

4. Reports I Generated
• Event Popularity Report – shows which events got the most registrations.
• Student Participation Report – shows how many events a student attended.
• Attendance % – percentage of students present in an event.
• Average Feedback – average rating (1–5) per event.
• Bonus: Top 3 active students in a college.
(Screenshots of these reports are included in the docs/ folder.)

5. Where I Used AI and Where I Deviated
• I used AI to brainstorm project structure, schema design, and API outlines.
• I followed AI suggestions for ER diagram, FastAPI setup, and routes.
• I deviated by:
o Writing this README in my own words.
o Simplifying some test flows.
o Adding my own screenshots and understanding.

6. What I Learned
• How to set up a FastAPI project with SQLite.
• How to create REST APIs for events, students, registration, attendance, and feedback.
• How to design an ER diagram and enforce constraints.
• Writing SQL queries for reporting.
• Presenting a project clearly for evaluation.

7. Limitations and Next Steps
• No authentication or role-based access yet (admin vs student).
• No front-end UI, only backend APIs.
• For real use, it needs better authorization and multi-college handling.
• Could add extra features: event cancellation, reminders, QR-based check-in.
• Future improvement: Deploy to cloud (Heroku/Railway) for demo access.

8. How to Test
• Follow the curl commands in docs/TESTING.md.
• Or import the Postman collection docs/postman_collection.json.
• Typical flow:
1. Create a college
2. Create a student
3. Create an event
4. Register the student
5. Mark attendance
6. Submit feedback
7. Generate reports and capture screenshots

