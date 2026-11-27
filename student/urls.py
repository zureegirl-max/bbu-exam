from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("students/", views.student_list, name="student_list"),
    path("students/register/", views.student_register, name="student_register"),
    path("students/<str:student_id>/update/", views.student_update, name="student_update"),
    path("students/<str:student_id>/delete/", views.student_delete, name="student_delete"),
    path("login/", views.user_login, name="login"),
    path("signup/", views.user_signup, name="signup"),
    path("logout/", views.user_logout, name="logout"),
]