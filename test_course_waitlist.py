import unittest
from course_waitlist import CourseOffering, ResultCode


class CourseOfferingTests(unittest.TestCase):
    def test_enroll_when_capacity_available(self):
        c = CourseOffering(2)
        self.assertEqual(c.enroll("A", True).code, ResultCode.ENROLLED)

    def test_full_course_waitlists_eligible_student(self):
        c = CourseOffering(1)
        c.enroll("A", True)
        self.assertEqual(c.enroll("B", True).code, ResultCode.WAITLISTED)

    def test_duplicate_enrolled_student(self):
        c = CourseOffering(2)
        c.enroll("A", True)
        self.assertEqual(c.enroll("A", True).code, ResultCode.ALREADY_ENROLLED)

    def test_duplicate_waitlist_student(self):
        c = CourseOffering(1)
        c.enroll("A", True)
        c.enroll("B", True)
        self.assertEqual(c.enroll("B", True).code, ResultCode.ALREADY_WAITLISTED)
        self.assertEqual(c.waitlist, ("B",))

    def test_prerequisite_failure(self):
        c = CourseOffering(1)
        self.assertEqual(c.enroll("A", False).code, ResultCode.PREREQUISITE_FAILED)

    def test_fifo_promotion(self):
        c = CourseOffering(1)
        c.enroll("A", True)
        c.enroll("B", True)
        c.enroll("C", True)
        result = c.drop("A")
        self.assertEqual(result.promoted_learner, "B")
        self.assertEqual(c.enrolled, ("B",))
        self.assertEqual(c.waitlist, ("C",))

    def test_skip_but_retain_ineligible_waitlisted_student(self):
        c = CourseOffering(1)
        c.enroll("A", True)
        c.enroll("B", True)
        c.enroll("C", True)
        c.set_prerequisite_status("B", False)
        result = c.drop("A")
        self.assertEqual(result.promoted_learner, "C")
        self.assertEqual(c.waitlist, ("B",))

    def test_invalid_drop(self):
        c = CourseOffering(1)
        self.assertEqual(c.drop("unknown").code, ResultCode.NOT_ENROLLED)

    def test_repeated_drop(self):
        c = CourseOffering(1)
        c.enroll("A", True)
        c.drop("A")
        self.assertEqual(c.drop("A").code, ResultCode.NOT_ENROLLED)

    def test_invalid_capacity_and_id(self):
        with self.assertRaises(ValueError):
            CourseOffering(0)
        c = CourseOffering(1)
        with self.assertRaises(ValueError):
            c.enroll("  ", True)


if __name__ == "__main__":
    unittest.main()
