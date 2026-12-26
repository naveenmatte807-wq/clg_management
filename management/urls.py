from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


urlpatterns = [

    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="registration/login.html"
        ),
        name="login"
    ),

    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    path("", views.dashboard, name="dashboard"),

    # HOD URLs

    path("hod/", views.hod_dashboard, name="hod_dashboard"),

    path("hod/students/", views.student_list, name="student_list"),
    path("hod/students/add/", views.add_student, name="add_student"),

    path("hod/staff/", views.staff_list, name="staff_list"),
    path("hod/staff/add/", views.add_staff, name="add_staff"),

    path("hod/courses/", views.course_list, name="course_list"),
    path("hod/courses/add/", views.add_course, name="add_course"),

    path("hod/subjects/", views.subject_list, name="subject_list"),
    path("hod/subjects/add/", views.add_subject, name="add_subject"),

    path("hod/leaves/", views.hod_leave_list, name="hod_leave_list"),

    path(
        "hod/leaves/<int:pk>/review/",
        views.review_leave,
        name="review_leave"
    ),

    path("hod/feedback/", views.hod_feedback_list, name="hod_feedback_list"),

    path(
        "hod/feedback/<int:pk>/reply/",
        views.reply_feedback,
        name="reply_feedback"
    ),

    path(
        "hod/attendance/",
        views.hod_attendance_list,
        name="hod_attendance_list"
    ),

    path("hod/results/", views.hod_result_list, name="hod_result_list"),

    # Staff URLs

    path("staff/", views.staff_dashboard, name="staff_dashboard"),

    path(
        "staff/attendance/",
        views.take_attendance,
        name="take_attendance"
    ),

    path("staff/results/add/", views.add_result, name="add_result"),

    path("staff/leave/", views.staff_leave, name="staff_leave"),

    path("staff/feedback/", views.staff_feedback, name="staff_feedback"),

    # Student URLs

    path("student/", views.student_dashboard, name="student_dashboard"),

    path(
        "student/attendance/",
        views.student_attendance,
        name="student_attendance"
    ),

    path("student/results/", views.student_results, name="student_results"),

    path("student/leave/", views.student_leave, name="student_leave"),

    path(
        "student/leave/history/",
        views.student_leave_history,
        name="student_leave_history"
    ),

    path(
        "student/feedback/",
        views.student_feedback,
        name="student_feedback"
    ),
]
