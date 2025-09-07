# Design Document — Campus Event Reporting

## Scope Recap
We need a minimal event reporting backend that tracks: events, student registrations, attendance, and feedback. It must expose endpoints/queries to report total registrations per event, attendance percentage, and average feedback; plus student participation and optional “top active students” and filtering by event type.

## Assumptions
- Multi-tenant: many colleges use the platform; each Student and Event belongs to a College.
- Event IDs are globally unique UUIDs, but every Event also stores `college_id` for tenancy.
- A student can only register for an Event within the same college.
- Duplicate registrations are prevented with a unique `(student_id, event_id)` constraint.
- Attendance is marked per student per event by creating/updating a record (present flag + timestamp).
- Feedback is optional, 1–5 rating, one feedback per student per event.
- Scale target: ~50 colleges × ~500 students × ~20 events/semester ⇒ comfortably fits SQLite for a prototype; migrate to Postgres for production.

## ER Diagram (Mermaid)
```mermaid
erDiagram
    COLLEGE ||--o{ STUDENT : has
    COLLEGE ||--o{ EVENT : hosts
    STUDENT ||--o{ REGISTRATION : registers
    EVENT ||--o{ REGISTRATION : has
    REGISTRATION ||--o| ATTENDANCE : has
    REGISTRATION ||--o| FEEDBACK : has

    COLLEGE {
        uuid id PK
        string name
        string domain
    }

    STUDENT {
        uuid id PK
        uuid college_id FK
        string name
        string email
        string roll_no
        datetime created_at
    }

    EVENT {
        uuid id PK
        uuid college_id FK
        string title
        string type  // Workshop|Fest|Seminar|Hackathon|Other
        string description
        datetime starts_at
        datetime ends_at
        datetime created_at
    }

    REGISTRATION {
        uuid id PK
        uuid student_id FK
        uuid event_id FK
        datetime registered_at
        UNIQUE student_id event_id
    }

    ATTENDANCE {
        uuid id PK
        uuid registration_id FK
        boolean present
        datetime marked_at
        UNIQUE registration_id
    }

    FEEDBACK {
        uuid id PK
        uuid registration_id FK
        integer rating // 1..5
        string comment
        datetime submitted_at
        UNIQUE registration_id
    }
```

## API Surface (FastAPI)
- `POST /colleges` — create a college.
- `POST /students` — create a student (with `college_id`).
- `POST /events` — create an event (with `college_id`, `type`, timing).
- `POST /events/{event_id}/register` — body: `student_id`.
- `POST /events/{event_id}/attendance` — body: `student_id`, `present` (default true).
- `POST /events/{event_id}/feedback` — body: `student_id`, `rating` (1–5), `comment?`.
- `GET  /reports/event-popularity` — returns events sorted by registrations desc.
- `GET  /reports/attendance/{event_id}` — returns attendance percentage for the event.
- `GET  /reports/feedback/{event_id}` — returns average rating for the event.
- `GET  /reports/student-participation/{student_id}` — count of attended events.
- `GET  /reports/top-active-students?college_id=&limit=3` — most events attended.
- `GET  /events?college_id=&type=` — list events, optional filter by type.

## Workflows (Mermaid Sequence)
### Registration → Attendance → Reporting
```mermaid
sequenceDiagram
    participant Admin
    participant API
    participant DB

    Admin->>API: POST /events (create event)
    API->>DB: insert Event

    Admin->>API: POST /students (create student)
    API->>DB: insert Student

    Student->>API: POST /events/{id}/register
    API->>DB: insert Registration (unique per student+event)

    Staff->>API: POST /events/{id}/attendance (student present)
    API->>DB: upsert Attendance

    Analyst->>API: GET /reports/event-popularity
    API->>DB: aggregate registrations per event
    API-->>Analyst: sorted report
```

## Edge Cases
- Duplicate registration: API returns 409 Conflict.
- Attendance without registration: 400 Bad Request.
- Feedback without attendance/registration: 400 Bad Request.
- Cancelled event (not implemented): would exclude from reports in future.
- Missing feedback: averages computed on available ratings only.

## Reporting Queries (conceptual SQL)
- Popularity:
  ```sql
  SELECT e.id, e.title, COUNT(r.id) AS registrations
  FROM event e
  LEFT JOIN registration r ON r.event_id = e.id
  WHERE e.college_id = :college_id
  GROUP BY e.id, e.title
  ORDER BY registrations DESC;
  ```

- Attendance % for event:
  ```sql
  SELECT
    SUM(CASE WHEN a.present THEN 1 ELSE 0 END)*100.0 / NULLIF(COUNT(r.id),0) AS attendance_pct
  FROM registration r
  LEFT JOIN attendance a ON a.registration_id = r.id
  WHERE r.event_id = :event_id;
  ```

- Average feedback for event:
  ```sql
  SELECT AVG(f.rating) AS avg_rating
  FROM registration r
  JOIN feedback f ON f.registration_id = r.id
  WHERE r.event_id = :event_id;
  ```

- Student participation count:
  ```sql
  SELECT COUNT(*) AS attended_events
  FROM registration r
  JOIN attendance a ON a.registration_id = r.id AND a.present = 1
  WHERE r.student_id = :student_id;
  ```

- Top active students (by attended events):
  ```sql
  SELECT s.id, s.name, COUNT(*) AS attended
  FROM student s
  JOIN registration r ON r.student_id = s.id
  JOIN attendance a ON a.registration_id = r.id AND a.present = 1
  WHERE s.college_id = :college_id
  GROUP BY s.id, s.name
  ORDER BY attended DESC
  LIMIT :limit;
  ```
