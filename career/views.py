from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Avg
from django.shortcuts import redirect, render

from .forms import (
    MentorshipRequestForm,
    MockInterviewForm,
    PracticeSessionForm,
    ResumeAnalysisForm,
    UserRegistrationForm,
    StudentProfileForm,
    MentorProfileForm,
    RecruiterProfileForm,
)
from .models import (
    CandidateScore,
    MentorProfile,
    MockInterview,
    PracticeSession,
    ResumeAnalysis,
    SkillModule,
    UserProfile,
)


def landing_page(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "career/landing.html")


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(user=user)  # Ensure profile exists
            auth_login(request, user)
            messages.success(request, "Account created! Now, please select your role.")
            return redirect("select-role")
    else:
        form = UserRegistrationForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def select_role(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.role != UserProfile.NONE:
        return redirect("dashboard")
    return render(request, "career/select_role.html")


@login_required
def complete_profile(request, role):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    # Map role strings to model constants and forms
    role_map = {
        "student": (UserProfile.STUDENT, StudentProfileForm),
        "mentor": (UserProfile.PROFESSIONAL, MentorProfileForm),
        "recruiter": (UserProfile.RECRUITER, RecruiterProfileForm),
    }
    
    if role not in role_map:
        return redirect("select-role")
        
    role_const, form_class = role_map[role]
    
    if request.method == "POST":
        form = form_class(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.role = role_const
            profile.save()
            
            # If mentor, ensure MentorProfile exists
            if role_const == UserProfile.PROFESSIONAL:
                MentorProfile.objects.get_or_create(
                    user=request.user,
                    defaults={"expertise": "To be updated", "bio": "New Mentor"}
                )
                
            messages.success(request, f"Profile updated as {role.capitalize()}! Verification is pending.")
            return redirect("dashboard")
    else:
        form = form_class(instance=profile)
        
    return render(request, "career/complete_profile.html", {"form": form, "role_name": role.capitalize()})


@login_required
def dashboard(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    
    # Redirect to onboarding if role is not selected
    if profile.role == UserProfile.NONE:
        return redirect("select-role")

    # Check if verified
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")

    metrics = {
        "students": UserProfile.objects.filter(role=UserProfile.STUDENT).count(),
        "mentors": MentorProfile.objects.count(),
        "modules": SkillModule.objects.count(),
        "avg_readiness": UserProfile.objects.aggregate(score=Avg("interview_readiness_score"))["score"] or 0,
    }
    recent_sessions = PracticeSession.objects.select_related("student", "module")[:5]
    top_candidates = sorted(
        CandidateScore.objects.select_related("candidate")[:20],
        key=lambda item: item.overall_score,
        reverse=True,
    )[:5]
    return render(
        request,
        "career/dashboard.html",
        {
            "profile": profile,
            "metrics": metrics,
            "recent_sessions": recent_sessions,
            "top_candidates": top_candidates,
        },
    )


def skill_modules(request):
    if not request.user.is_authenticated:
        return redirect("login")
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")
        
    form = PracticeSessionForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            session = form.save(commit=False)
            session.student = request.user
            session.save()
            _refresh_candidate_score(request.user)
            messages.success(request, "Practice session saved and readiness metrics updated.")
            return redirect("skill-modules")

    modules = SkillModule.objects.all().order_by("category", "title")
    sessions = PracticeSession.objects.select_related("module", "student")
    if request.user.is_authenticated:
        sessions = sessions.filter(student=request.user)
    return render(request, "career/skill_modules.html", {"modules": modules, "form": form, "sessions": sessions[:8]})


@login_required
def mock_interview(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")
        
    form = MockInterviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        interview = form.save(commit=False)
        interview.student = request.user
        interview.evaluate()
        interview.save()
        _refresh_candidate_score(request.user)
        messages.success(request, "Mock interview evaluated with AI-style feedback.")
        return redirect("mock-interview")

    interviews = MockInterview.objects.filter(student=request.user).select_related("question")[:6]
    return render(request, "career/interview.html", {"form": form, "interviews": interviews})


@login_required
def resume_analysis(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")
        
    form = ResumeAnalysisForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        analysis = form.save(commit=False)
        analysis.student = request.user
        analysis.analyze()
        analysis.save()
        _refresh_candidate_score(request.user)
        messages.success(request, "Resume analyzed against company-specific requirements.")
        return redirect("resume-analysis")

    analyses = ResumeAnalysis.objects.filter(student=request.user)[:5]
    return render(request, "career/resume_analysis.html", {"form": form, "analyses": analyses})


@login_required
def mentors(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")
        
    form = MentorshipRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        mentorship_request = form.save(commit=False)
        mentorship_request.student = request.user
        mentorship_request.save()
        messages.success(request, "Mentorship request sent.")
        return redirect("mentors")

    mentor_list = MentorProfile.objects.select_related("user").all()
    my_requests = request.user.mentorship_requests.select_related("mentor", "mentor__user")[:5]
    return render(request, "career/mentors.html", {"form": form, "mentors": mentor_list, "my_requests": my_requests})


def recruiter_dashboard(request):
    if not request.user.is_authenticated:
        return redirect("login")
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if not profile.is_verified:
        return render(request, "career/pending_approval.html")
        
    candidates = sorted(
        CandidateScore.objects.select_related("candidate", "candidate__userprofile").all(),
        key=lambda item: item.overall_score,
        reverse=True,
    )
    return render(request, "career/recruiter_dashboard.html", {"candidates": candidates})


def _refresh_candidate_score(user: User):
    score, _ = CandidateScore.objects.get_or_create(candidate=user)
    sessions = PracticeSession.objects.filter(student=user).select_related("module")
    by_category = {}
    for category in [SkillModule.APTITUDE, SkillModule.CODING, SkillModule.COMMUNICATION]:
        values = [session.score for session in sessions if session.module.category == category]
        by_category[category] = round(sum(values) / len(values)) if values else 0

    score.aptitude_score = by_category[SkillModule.APTITUDE]
    score.coding_score = by_category[SkillModule.CODING]
    score.communication_score = by_category[SkillModule.COMMUNICATION]
    latest_resume = ResumeAnalysis.objects.filter(student=user).first()
    latest_interview = MockInterview.objects.filter(student=user).first()
    score.resume_score = latest_resume.match_score if latest_resume else score.resume_score
    score.interview_score = latest_interview.score if latest_interview else score.interview_score
    score.save()

    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.practical_skill_score = round((score.aptitude_score + score.coding_score) / 2)
    profile.communication_score = score.communication_score
    profile.interview_readiness_score = score.interview_score
    profile.save()
