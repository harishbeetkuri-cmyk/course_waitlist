# Design Specification

`CourseOffering` is the service boundary for one course. The command-line menu calls its
methods and displays their results.

## Data structures
- `capacity`: maximum enrolled students.
- `_enrolled`: set of enrolled student IDs.
- `_waitlist`: FIFO deque of waiting student IDs.
- `_prerequisite_status`: latest eligibility value for each known student.
- `_lock`: protects operations within this process.

## Invariants
- Enrollment never exceeds capacity.
- A student cannot be both enrolled and waitlisted.
- Waitlist IDs are unique.
- Duplicate requests and invalid drops do not corrupt state.

## Waitlist policy
Only eligible students may join. If a waitlisted student's eligibility later changes to
false, they retain their position. When a seat opens, the queue is scanned from the front;
the earliest currently eligible student is promoted and ineligible students are skipped.

## Concurrency and persistence
An `RLock` protects in-process operations. A production database implementation should
perform drop and promotion in one database transaction with suitable row locking.
The prototype stores state in memory and does not preserve it after exit.

## Limitations
One offering only; no database, login, frontend, notifications, or prerequisite-system
integration. Student IDs and prerequisite status are entered by the operator.
