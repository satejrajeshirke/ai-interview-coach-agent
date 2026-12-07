import unittest

from interview_coach import InterviewCoachAgent


class TestInterviewCoachAgent(unittest.TestCase):
    def test_prioritizes_gap_skills_and_triggers_followup_on_brief_answer(self):
        agent = InterviewCoachAgent(
            role="AI Engineer",
            resume_skills=["Python"],
            jd_skills=["Python", "Kubernetes"],
        )
        q1 = agent.next_question()
        self.assertIsNotNone(q1)
        self.assertEqual(q1.topic, "Kubernetes")
        self.assertTrue(q1.is_gap_skill)

        # Brief answer should trigger a follow-up question next
        agent.submit_answer(q1, "I use pods.")
        q2 = agent.next_question()
        self.assertIsNotNone(q2)
        self.assertTrue(q2.is_followup)
        self.assertEqual(q2.topic, "Kubernetes")

    def test_generate_report_computes_overall_and_weak_areas(self):
        agent = InterviewCoachAgent("Backend Engineer", ["FastAPI"], ["FastAPI"])
        q = agent.next_question()
        agent.submit_answer(q, "short")
        report = agent.generate_report()
        self.assertGreater(report.overall_score, 0.0)
        self.assertIn("FastAPI", report.weak_areas)


if __name__ == "__main__":
    unittest.main()
