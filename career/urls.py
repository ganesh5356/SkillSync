from django.urls import path

from . import views


urlpatterns = [
    path("", views.landing_page, name="landing"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("register/", views.register, name="register"),
    path("select-role/", views.select_role, name="select-role"),
    path("complete-profile/<str:role>/", views.complete_profile, name="complete-profile"),
    path("skills/", views.skill_modules, name="skill-modules"),
    path("mock-interview/", views.mock_interview, name="mock-interview"),
    path("resume-analysis/", views.resume_analysis, name="resume-analysis"),
    path("mentors/", views.mentors, name="mentors"),
    path("recruiter-dashboard/", views.recruiter_dashboard, name="recruiter-dashboard"),
]
