from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from career.models import CandidateScore, InterviewQuestion, MentorProfile, SkillModule, UserProfile


class Command(BaseCommand):
    help = "Seed SkillSync AI with demo users, modules, questions, mentors, and candidate metrics."

    def handle(self, *args, **options):
        student = self._user("student_demo", "Student", "Demo")
        mentor = self._user("mentor_demo", "Mentor", "Demo")
        recruiter = self._user("recruiter_demo", "Recruiter", "Demo")

        UserProfile.objects.update_or_create(
            user=student,
            defaults={
                "role": UserProfile.STUDENT,
                "headline": "Final-year student preparing for product engineering roles",
                "college_or_company": "Demo Institute of Technology",
                "target_role": "Django Backend Developer",
                "practical_skill_score": 76,
                "interview_readiness_score": 68,
                "communication_score": 72,
            },
        )
        UserProfile.objects.update_or_create(
            user=mentor,
            defaults={
                "role": UserProfile.PROFESSIONAL,
                "headline": "Senior Software Engineer and interview mentor",
                "college_or_company": "TechWorks India",
            },
        )
        UserProfile.objects.update_or_create(
            user=recruiter,
            defaults={
                "role": UserProfile.RECRUITER,
                "headline": "Campus hiring specialist",
                "college_or_company": "HireBridge",
            },
        )

        modules = [
            ("Quantitative Aptitude Sprint", SkillModule.APTITUDE, "Practice number systems, percentages, time-work, and data interpretation.", "Beginner", 45),
            ("Django Coding Lab", SkillModule.CODING, "Solve backend tasks involving models, forms, templates, and SQL-backed workflows.", "Intermediate", 60),
            ("Communication Clarity", SkillModule.COMMUNICATION, "Improve structured answers, professional tone, and confidence in HR rounds.", "Beginner", 35),
            ("Company Resume Targeting", SkillModule.RESUME, "Align resume evidence with role-specific keywords and business expectations.", "Intermediate", 40),
            ("Technical Interview Readiness", SkillModule.INTERVIEW, "Practice project explanation, problem solving, tradeoffs, and behavioral answers.", "Intermediate", 50),
        ]
        for title, category, description, difficulty, minutes in modules:
            SkillModule.objects.update_or_create(
                title=title,
                defaults={
                    "category": category,
                    "description": description,
                    "difficulty": difficulty,
                    "estimated_minutes": minutes,
                },
            )

        questions = [
            (
                "Explain a project where you used Django to solve a real problem.",
                "Backend Development",
                "django,models,views,database,problem,impact",
            ),
            (
                "How would you improve your communication during a client-facing interview?",
                "Communication",
                "structure,clarity,example,listen,confidence",
            ),
            (
                "Describe how you prepare for aptitude and coding assessments.",
                "Career Readiness",
                "practice,patterns,time,analysis,feedback",
            ),
        ]
        for question, skill_area, keywords in questions:
            InterviewQuestion.objects.update_or_create(
                question=question,
                defaults={"skill_area": skill_area, "expected_keywords": keywords},
            )

        MentorProfile.objects.update_or_create(
            user=mentor,
            defaults={
                "expertise": "Django, system design, interview preparation",
                "years_experience": 7,
                "referral_available": True,
                "bio": "Helps students translate academic projects into industry-ready stories and practical interview answers.",
            },
        )

        CandidateScore.objects.update_or_create(
            candidate=student,
            defaults={
                "aptitude_score": 78,
                "coding_score": 82,
                "communication_score": 74,
                "resume_score": 70,
                "interview_score": 68,
            },
        )

        self.stdout.write(self.style.SUCCESS("SkillSync AI demo data seeded."))

    def _user(self, username, first_name, last_name):
        user, created = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        user.email = f"{username}@skillsync.local"
        if created:
            user.set_password("skillsync123")
        user.save()
        return user
