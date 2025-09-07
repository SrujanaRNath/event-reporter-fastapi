# Quick Test with curl

## 1) Create a college
curl -X POST http://127.0.0.1:8000/colleges -H "Content-Type: application/json" -d '{"name":"ABC College","domain":"abc.edu"}'

## 2) Create a student
# Replace COLLEGE_ID with the ID from step 1
curl -X POST http://127.0.0.1:8000/students -H "Content-Type: application/json" -d '{"college_id":"COLLEGE_ID","name":"Srujana","email":"srujana@example.com"}'

## 3) Create an event
# Replace COLLEGE_ID
curl -X POST http://127.0.0.1:8000/events -H "Content-Type: application/json" -d '{"college_id":"COLLEGE_ID","title":"Intro to Git","type":"Workshop","starts_at":"2025-09-10T10:00:00","ends_at":"2025-09-10T13:00:00"}'

## 4) Register the student
# Replace EVENT_ID and STUDENT_ID
curl -X POST http://127.0.0.1:8000/events/EVENT_ID/register -H "Content-Type: application/json" -d '{"student_id":"STUDENT_ID"}'

## 5) Mark attendance
curl -X POST http://127.0.0.1:8000/events/EVENT_ID/attendance -H "Content-Type: application/json" -d '{"student_id":"STUDENT_ID","present":true}'

## 6) Submit feedback
curl -X POST http://127.0.0.1:8000/events/EVENT_ID/feedback -H "Content-Type: application/json" -d '{"student_id":"STUDENT_ID","rating":5,"comment":"Great!"}'

## 7) Reports
# Popularity (by registrations)
curl 'http://127.0.0.1:8000/reports/event-popularity?college_id=COLLEGE_ID'

# Attendance %
curl 'http://127.0.0.1:8000/reports/attendance/EVENT_ID'

# Average feedback
curl 'http://127.0.0.1:8000/reports/feedback/EVENT_ID'

# Student participation
curl 'http://127.0.0.1:8000/reports/student-participation/STUDENT_ID'

# Top active students
curl 'http://127.0.0.1:8000/reports/top-active-students?college_id=COLLEGE_ID&limit=3'
