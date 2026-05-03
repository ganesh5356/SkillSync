from django.conf import settings
from django.db import models
from django.urls import reverse


class UserProfile(models.Model):
    NONE = "none"
    STUDENT = "student"
    PROFESSIONAL = "professional"
    RECRUITER = "recruiter"
    ROLE_CHOICES = [
        (NONE, "Unselected"),
        (STUDENT, "Student"),
        (PROFESSIONAL, "Professional / Mentor"),
        (RECRUITER, "Recruiter"),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=24, choices=ROLE_CHOICES, default=NONE)
    headline = models.CharField(max_length=160, blank=True)
    college_or_company = models.CharField(max_length=140, blank=True)
    target_role = models.CharField(max_length=120, blank=True)
    practical_skill_score = models.PositiveSmallIntegerField(default=0)
    interview_readiness_score = models.PositiveSmallIntegerField(default=0)
    communication_score = models.PositiveSmallIntegerField(default=0)
    verification_document = models.FileField(upload_to="verifications/", blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()})"

    @property
    def readiness_score(self):
        scores = [
            self.practical_skill_score,
            self.interview_readiness_score,
            self.communication_score,
        ]
        return round(sum(scores) / len(scores))


class SkillModule(models.Model):
    APTITUDE = "aptitude"
    CODING = "coding"
    COMMUNICATION = "communication"
    RESUME = "resume"
    INTERVIEW = "interview"
    CATEGORY_CHOICES = [
        (APTITUDE, "Aptitude"),
        (CODING, "Coding"),
        (COMMUNICATION, "Communication"),
        (RESUME, "Resume"),
        (INTERVIEW, "Interview"),
    ]

    title = models.CharField(max_length=120)
    category = models.CharField(max_length=24, choices=CATEGORY_CHOICES)
    description = models.TextField()
    difficulty = models.CharField(max_length=40, default="Beginner")
    estimated_minutes = models.PositiveIntegerField(default=30)

    def __str__(self):
        return self.title


class PracticeSession(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    module = models.ForeignKey(SkillModule, on_delete=models.CASCADE)
    score = models.PositiveSmallIntegerField()
    notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-completed_at"]

    def __str__(self):
        return f"{self.student.username} - {self.module.title}: {self.score}"


class InterviewQuestion(models.Model):
    question = models.TextField()
    skill_area = models.CharField(max_length=80)
    expected_keywords = models.CharField(
        max_length=255,
        help_text="Comma-separated keywords used by the demo evaluator.",
    )

    def keyword_list(self):
        return [word.strip().lower() for word in self.expected_keywords.split(",") if word.strip()]

    def __str__(self):
        return self.question[:80]


class MockInterview(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question = models.ForeignKey(InterviewQuestion, on_delete=models.PROTECT)
    answer = models.TextField()
    score = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def evaluate(self):
        answer = self.answer.lower()
        matched = [keyword for keyword in self.question.keyword_list() if keyword in answer]
        structure_bonus = 15 if len(self.answer.split()) >= 45 else 0
        self.score = min(100, 40 + (len(matched) * 12) + structure_bonus)
        if self.score >= 80:
            self.feedback = "Strong answer with relevant keywords, practical examples, and enough depth."
        elif self.score >= 60:
            self.feedback = "Good direction. Add more concrete examples and connect your answer to the role."
        else:
            self.feedback = "Needs improvement. Cover the core concepts, give a structured example, and close with impact."


class ResumeAnalysis(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    target_company = models.CharField(max_length=120)
    target_role = models.CharField(max_length=120)
    resume_text = models.TextField()
    required_keywords = models.CharField(max_length=255)
    match_score = models.PositiveSmallIntegerField(default=0)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "resume analyses"

    def analyze(self):
        resume = self.resume_text.lower()
        keywords = [word.strip().lower() for word in self.required_keywords.split(",") if word.strip()]
        matched = [keyword for keyword in keywords if keyword in resume]
        self.match_score = round((len(matched) / max(len(keywords), 1)) * 100)
        missing = [keyword for keyword in keywords if keyword not in matched]
        if missing:
            self.feedback = "Add evidence for: " + ", ".join(missing[:8])
        else:
            self.feedback = "Excellent match. Your resume strongly reflects the target requirements."


class MentorProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    expertise = models.CharField(max_length=160)
    years_experience = models.PositiveSmallIntegerField(default=1)
    referral_available = models.BooleanField(default=False)
    bio = models.TextField()

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.expertise}"


class MentorshipRequest(models.Model):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    STATUS_CHOICES = [
        (PENDING, "Pending"),
        (ACCEPTED, "Accepted"),
        (DECLINED, "Declined"),
    ]

    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="mentorship_requests", on_delete=models.CASCADE)
    mentor = models.ForeignKey(MentorProfile, related_name="requests", on_delete=models.CASCADE)
    goal = models.TextField()
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Referral(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    mentor = models.ForeignKey(MentorProfile, on_delete=models.CASCADE)
    company = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class CandidateScore(models.Model):
    candidate = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    aptitude_score = models.PositiveSmallIntegerField(default=0)
    coding_score = models.PositiveSmallIntegerField(default=0)
    communication_score = models.PositiveSmallIntegerField(default=0)
    resume_score = models.PositiveSmallIntegerField(default=0)
    interview_score = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    @property
    def overall_score(self):
        scores = [
            self.aptitude_score,
            self.coding_score,
            self.communication_score,
            self.resume_score,
            self.interview_score,
        ]
        return round(sum(scores) / len(scores))

    def get_absolute_url(self):
        return reverse("recruiter-dashboard")
