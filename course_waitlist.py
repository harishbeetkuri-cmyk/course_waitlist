from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum
from threading import RLock


class ResultCode(str, Enum):
    ENROLLED = "enrolled"
    WAITLISTED = "waitlisted"
    ALREADY_ENROLLED = "already_enrolled"
    ALREADY_WAITLISTED = "already_waitlisted"
    PREREQUISITE_FAILED = "prerequisite_failed"
    NOT_ENROLLED = "not_enrolled"


@dataclass(frozen=True)
class OperationResult:
    code: ResultCode
    message: str
    promoted_learner: str | None = None


class CourseOffering:
    """
    One course offering stored in memory.

    Policy:
    - Only learners meeting prerequisites can enroll or join the waitlist.
    - A learner can be enrolled or waitlisted only once.
    - If a waitlisted learner becomes ineligible, retain their queue position.
    - During promotion, skip ineligible learners and promote the earliest
      currently eligible learner.
    """

    def __init__(self, capacity: int):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError("Capacity must be a positive integer.")

        self.capacity = capacity
        self._enrolled: set[str] = set()
        self._waitlist: deque[str] = deque()
        self._prerequisite_status: dict[str, bool] = {}
        self._lock = RLock()

    @staticmethod
    def _validate_learner_id(learner_id: str) -> str:
        if not isinstance(learner_id, str) or not learner_id.strip():
            raise ValueError("Student ID cannot be empty.")
        return learner_id.strip()

    def enroll(self, learner_id: str, prerequisites_met: bool) -> OperationResult:
        learner_id = self._validate_learner_id(learner_id)

        with self._lock:
            self._prerequisite_status[learner_id] = bool(prerequisites_met)

            if learner_id in self._enrolled:
                return OperationResult(ResultCode.ALREADY_ENROLLED,
                                       f"{learner_id} is already enrolled.")

            if learner_id in self._waitlist:
                return OperationResult(ResultCode.ALREADY_WAITLISTED,
                                       f"{learner_id} is already on the waitlist.")

            if not prerequisites_met:
                return OperationResult(ResultCode.PREREQUISITE_FAILED,
                                       f"{learner_id} does not meet the prerequisites.")

            if len(self._enrolled) < self.capacity:
                self._enrolled.add(learner_id)
                self._assert_invariants()
                return OperationResult(ResultCode.ENROLLED,
                                       f"{learner_id} enrolled successfully.")

            self._waitlist.append(learner_id)
            self._assert_invariants()
            return OperationResult(ResultCode.WAITLISTED,
                                   f"{learner_id} added to the waitlist.")

    def drop(self, learner_id: str) -> OperationResult:
        learner_id = self._validate_learner_id(learner_id)

        with self._lock:
            if learner_id not in self._enrolled:
                return OperationResult(ResultCode.NOT_ENROLLED,
                                       f"{learner_id} is not currently enrolled.")

            self._enrolled.remove(learner_id)
            promoted = self._promote_next_eligible()
            self._assert_invariants()

            if promoted:
                return OperationResult(ResultCode.ENROLLED,
                                       f"{learner_id} dropped; {promoted} was promoted.",
                                       promoted_learner=promoted)

            return OperationResult(ResultCode.ENROLLED,
                                   f"{learner_id} dropped. No eligible waitlisted student to promote.")

    def _promote_next_eligible(self) -> str | None:
        for learner_id in self._waitlist:
            if self._prerequisite_status.get(learner_id, False):
                self._waitlist.remove(learner_id)
                self._enrolled.add(learner_id)
                return learner_id
        return None

    def set_prerequisite_status(self, learner_id: str, prerequisites_met: bool) -> None:
        learner_id = self._validate_learner_id(learner_id)
        with self._lock:
            self._prerequisite_status[learner_id] = bool(prerequisites_met)

    def _assert_invariants(self) -> None:
        assert len(self._enrolled) <= self.capacity
        assert len(self._waitlist) == len(set(self._waitlist))
        assert self._enrolled.isdisjoint(self._waitlist)

    @property
    def enrolled(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(sorted(self._enrolled))

    @property
    def waitlist(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(self._waitlist)

    @property
    def available_seats(self) -> int:
        with self._lock:
            return self.capacity - len(self._enrolled)


def read_yes_no(prompt: str) -> bool:
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please enter y or n.")


def run_menu() -> None:
    print("=== Course Enrollment and Waitlist System ===")
    while True:
        try:
            capacity = int(input("Enter course capacity: ").strip())
            course = CourseOffering(capacity)
            break
        except ValueError as error:
            print(f"Invalid capacity: {error}")

    while True:
        print("\n========== MAIN MENU ==========")
        print("1. Enroll new student")
        print("2. Drop enrolled student")
        print("3. View enrolled students")
        print("4. View waitlist")
        print("5. View course status")
        print("6. Update a waitlisted student's prerequisite status")
        print("0. Exit")
        print("===============================")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                student_id = input("Enter student ID: ").strip()
                eligible = read_yes_no("Has the student met the prerequisites? (y/n): ")
                result = course.enroll(student_id, eligible)
                print("\n" + result.message)

            elif choice == "2":
                student_id = input("Enter student ID to drop: ").strip()
                result = course.drop(student_id)
                print("\n" + result.message)

            elif choice == "3":
                print("\nEnrolled students:")
                if course.enrolled:
                    for number, student in enumerate(course.enrolled, start=1):
                        print(f"{number}. {student}")
                else:
                    print("No students are currently enrolled.")

            elif choice == "4":
                print("\nWaitlisted students (FIFO order):")
                if course.waitlist:
                    for number, student in enumerate(course.waitlist, start=1):
                        print(f"{number}. {student}")
                else:
                    print("The waitlist is empty.")

            elif choice == "5":
                print("\nCourse status")
                print(f"Capacity: {course.capacity}")
                print(f"Enrolled: {len(course.enrolled)}")
                print(f"Available seats: {course.available_seats}")
                print(f"Waitlist size: {len(course.waitlist)}")

            elif choice == "6":
                student_id = input("Enter waitlisted student ID: ").strip()
                eligible = read_yes_no("Does the student now meet prerequisites? (y/n): ")
                course.set_prerequisite_status(student_id, eligible)
                print("Prerequisite status updated.")

            elif choice == "0":
                print("Thank you. Exiting the application.")
                break

            else:
                print("Invalid choice. Please select an option from the menu.")

        except ValueError as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    run_menu()
