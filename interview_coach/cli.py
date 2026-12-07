"""Runnable CLI example for InterviewCoachAgent."""

from __future__ import annotations

from .coach import InterviewCoachAgent


def main() -> None:
    agent = InterviewCoachAgent(
        role="AI Engineer",
        resume_skills=["Python", "FastAPI", "LangChain"],
        jd_skills=["Python", "Kubernetes"],
    )
    sample_answers = {
        "Kubernetes": "I would deploy FastAPI pods.",  # brief -> triggers follow-up
        "Python": "In my FastAPI service, I profiled async endpoints, reduced p95 latency by 40%, and improved throughput.",
    }

    while (q := agent.next_question()) is not None:
        print(f"\n[Q - {q.topic}] {q.prompt}")
        ans = sample_answers.get(q.topic, "We used horizontal pod autoscaling, readiness probes, and resource limits to handle traffic spikes.")
        if q.is_followup:
            ans = "For Kubernetes, we configured readiness probes, HPA on CPU/memory, and graceful shutdown to prevent dropped requests."
        turn = agent.submit_answer(q, ans)
        print(f"[Score] avg={turn.score.average}/5 | {turn.feedback}")

    report = agent.generate_report()
    print(f"\n=== Final Report ({report.role}) ===")
    print(f"Overall: {report.overall_score}/5 | Weak areas: {report.weak_areas}")


if __name__ == "__main__":
    main()
