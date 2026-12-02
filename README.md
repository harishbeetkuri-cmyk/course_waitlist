# Course Enrollment and Waitlist System

## Requirements
- Python 3.10+
- No third-party libraries

## Run
```bash
python course_waitlist.py
```
Enter the course capacity when prompted, then use the numbered menu.

## Run tests
```bash
python -m unittest -v
```

## Menu options
1. Enroll new student
2. Drop enrolled student
3. View enrolled students
4. View waitlist in FIFO order
5. View course status
6. Update a waitlisted student's prerequisite status
0. Exit

## Policy assumptions
- Only students meeting prerequisites can initially enroll or join the waitlist.
- A student can be enrolled or waitlisted only once.
- A waitlisted student who becomes ineligible remains in their queue position.
- On promotion, ineligible students are skipped; the earliest eligible student is promoted.
- This is an in-memory, single-course prototype. Data is cleared when the program exits.
