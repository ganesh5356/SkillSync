from django.contrib import admin

from .models import (
    CandidateScore,
    InterviewQuestion,
    MentorProfile,
    MentorshipRequest,
    MockInterview,
    PracticeSession,
    Referral,
    ResumeAnalysis,
    SkillModule,
    UserProfile,
)


admin.site.register(UserProfile)
admin.site.register(SkillModule)
admin.site.register(PracticeSession)
admin.site.register(InterviewQuestion)
admin.site.register(MockInterview)
admin.site.register(ResumeAnalysis)
admin.site.register(MentorProfile)
admin.site.register(MentorshipRequest)
admin.site.register(Referral)
admin.site.register(CandidateScore)
