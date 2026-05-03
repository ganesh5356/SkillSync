from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import MockInterview, ResumeAnalysis, MentorshipRequest, PracticeSession, UserProfile


class PracticeSessionForm(forms.ModelForm):
    class Meta:
        model = PracticeSession
        fields = ["module", "score", "notes"]
        widgets = {
            "notes": forms.Textarea(attrs={"rows": 3}),
            "score": forms.NumberInput(attrs={"min": 0, "max": 100}),
        }


class MockInterviewForm(forms.ModelForm):
    class Meta:
        model = MockInterview
        fields = ["question", "answer"]
        widgets = {"answer": forms.Textarea(attrs={"rows": 7, "placeholder": "Type your interview response here..."})}


class ResumeAnalysisForm(forms.ModelForm):
    class Meta:
        model = ResumeAnalysis
        fields = ["target_company", "target_role", "required_keywords", "resume_text"]
        widgets = {
            "required_keywords": forms.TextInput(
                attrs={"placeholder": "python, django, sql, communication, problem solving"}
            ),
            "resume_text": forms.Textarea(attrs={"rows": 9, "placeholder": "Paste resume content here..."}),
        }


class MentorshipRequestForm(forms.ModelForm):
    class Meta:
        model = MentorshipRequest
        fields = ["mentor", "goal"]
        widgets = {"goal": forms.Textarea(attrs={"rows": 4, "placeholder": "What guidance or referral support do you need?"})}


class UserRegistrationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("email",)


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["headline", "college_or_company", "target_role", "verification_document"]
        labels = {
            "college_or_company": "College Name",
            "verification_document": "Student ID or Degree (PDF/Image)",
        }


class MentorProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["headline", "college_or_company", "verification_document"]
        labels = {
            "college_or_company": "Current Company",
            "verification_document": "Professional ID or LinkedIn Profile PDF",
        }


class RecruiterProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ["headline", "college_or_company", "verification_document"]
        labels = {
            "college_or_company": "Hiring Company",
            "verification_document": "Employee ID or Work Email Verification PDF",
        }
