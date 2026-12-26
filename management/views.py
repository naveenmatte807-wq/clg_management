from django.shortcuts import render
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.views.decorators.http import require_POST

from .decorators import role_required

from .forms import (
    StudentCreateForm,
    StaffCreateForm,
    CourseForm,
    SubjectForm,
    ResultForm,
    LeaveApplicationForm,
    FeedbackForm,
    FeedbackReplyForm,
)

from .models import (
    Attendance,
    Course,
    Feedback,
    LeaveApplication,
    Result,
    StaffProfile,
    StudentProfile,
    Subject,
)

User = get_user_model()


def dashboard(request):

    if not request.user.is_authenticated:
        return redirect("login")

    if request.user.role == User.Role.HOD:
        return redirect("hod_dashboard")

    if request.user.role == User.Role.STAFF:
        return redirect("staff_dashboard")

    if request.user.role == User.Role.STUDENT:
        return redirect("student_dashboard")

    return HttpResponseForbidden("No dashboard assigned.")


# ---------------- HOD DASHBOARD ----------------

@role_required(User.Role.HOD)
def hod_dashboard(request):

    context = {
        "student_count": StudentProfile.objects.count(),
        "staff_count": StaffProfile.objects.count(),
        "course_count": Course.objects.count(),
        "subject_count": Subject.objects.count(),

        "pending_leaves": LeaveApplication.objects.filter(
            status=LeaveApplication.Status.PENDING
        ).count(),

        "recent_leaves": LeaveApplication.objects.select_related(
            "user"
        )[:5],
    }

    return render(
        request,
        "management/hod_dashboard.html",
        context
    )


@role_required(User.Role.HOD)
def student_list(request):

    students = StudentProfile.objects.select_related(
        "user", "course"
    )

    rows = [
        (
            student.roll_number,
            student.user.get_full_name(),
            student.user.email,
            student.course.name,
            student.admission_year
        )
        for student in students
    ]

    return render(request, "management/records.html", {
        "title": "Students",
        "headers": [
            "Roll Number", "Name", "Email", "Course", "Admission Year"
        ],
        "rows": rows,
        "add_url": "add_student",
    })


@role_required(User.Role.HOD)
def add_student(request):

    form = StudentCreateForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        data = form.cleaned_data

        with transaction.atomic():

            user = User.objects.create_user(
                username=data["username"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                email=data["email"],
                role=User.Role.STUDENT,
            )

            StudentProfile.objects.create(
                user=user,
                roll_number=data["roll_number"],
                course=data["course"],
                admission_year=data["admission_year"],
            )

        messages.success(request, "Student created successfully.")

        return redirect("student_list")

    return render(request, "management/form.html", {
        "title": "Add Student",
        "form": form,
    })


@role_required(User.Role.HOD)
def staff_list(request):

    staff = StaffProfile.objects.select_related("user")

    rows = [
        (
            item.user.username,
            item.user.get_full_name(),
            item.user.email,
            item.department,
            item.subjects.count()
        )
        for item in staff
    ]

    return render(request, "management/records.html", {
        "title": "Staff",
        "headers": [
            "Username", "Name", "Email", "Department", "Subjects"
        ],
        "rows": rows,
        "add_url": "add_staff",
    })


@role_required(User.Role.HOD)
def add_staff(request):

    form = StaffCreateForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        data = form.cleaned_data

        with transaction.atomic():

            user = User.objects.create_user(
                username=data["username"],
                password=data["password"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                email=data["email"],
                role=User.Role.STAFF,
            )

            StaffProfile.objects.create(
                user=user,
                department=data["department"]
            )

        messages.success(request, "Staff member created.")

        return redirect("staff_list")

    return render(request, "management/form.html", {
        "title": "Add Staff",
        "form": form,
    })


@role_required(User.Role.HOD)
def course_list(request):

    courses = Course.objects.annotate(
        student_total=Count("students")
    )

    rows = [
        (
            course.code,
            course.name,
            course.student_total,
            course.subjects.count()
        )
        for course in courses
    ]

    return render(request, "management/records.html", {
        "title": "Courses",
        "headers": ["Code", "Course", "Students", "Subjects"],
        "rows": rows,
        "add_url": "add_course",
    })


@role_required(User.Role.HOD)
def add_course(request):

    form = CourseForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(request, "Course added successfully.")

        return redirect("course_list")

    return render(request, "management/form.html", {
        "title": "Add Course",
        "form": form,
    })


@role_required(User.Role.HOD)
def subject_list(request):

    subjects = Subject.objects.select_related(
        "course", "staff__user"
    )

    rows = [
        (
            item.code,
            item.name,
            item.course.name,
            item.staff.user.get_full_name()
            if item.staff else "Not assigned"
        )
        for item in subjects
    ]

    return render(request, "management/records.html", {
        "title": "Subjects",
        "headers": ["Code", "Subject", "Course", "Assigned Staff"],
        "rows": rows,
        "add_url": "add_subject",
    })


@role_required(User.Role.HOD)
def add_subject(request):

    form = SubjectForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        form.save()

        messages.success(request, "Subject added successfully.")

        return redirect("subject_list")

    return render(request, "management/form.html", {
        "title": "Add Subject",
        "form": form,
    })


@role_required(User.Role.HOD)
def hod_leave_list(request):

    leaves = LeaveApplication.objects.select_related(
        "user", "reviewed_by"
    )

    return render(request, "management/leave_list.html", {
        "title": "Leave Applications",
        "leaves": leaves,
        "can_review": True,
    })


@role_required(User.Role.HOD)
@require_POST
def review_leave(request, pk):

    leave = get_object_or_404(LeaveApplication, pk=pk)

    action = request.POST.get("action")

    if leave.status != LeaveApplication.Status.PENDING:

        messages.warning(request, "Application already reviewed.")

    elif action == "approve":

        leave.status = LeaveApplication.Status.APPROVED
        leave.reviewed_by = request.user
        leave.save(update_fields=["status", "reviewed_by"])

        messages.success(request, "Leave approved.")

    elif action == "reject":

        leave.status = LeaveApplication.Status.REJECTED
        leave.reviewed_by = request.user
        leave.save(update_fields=["status", "reviewed_by"])

        messages.success(request, "Leave rejected.")

    else:

        messages.error(request, "Invalid action.")

    return redirect("hod_leave_list")


@role_required(User.Role.HOD)
def hod_feedback_list(request):

    feedback = Feedback.objects.select_related(
        "user", "responded_by"
    )

    return render(request, "management/feedback_list.html", {
        "title": "Feedback",
        "feedback_items": feedback,
    })


@role_required(User.Role.HOD)
def reply_feedback(request, pk):

    item = get_object_or_404(Feedback, pk=pk)

    form = FeedbackReplyForm(
        request.POST or None,
        instance=item
    )

    if request.method == "POST" and form.is_valid():

        saved = form.save(commit=False)
        saved.responded_by = request.user
        saved.save()

        messages.success(request, "Feedback response saved.")

        return redirect("hod_feedback_list")

    return render(request, "management/form.html", {
        "title": "Respond to Feedback",
        "form": form,
    })


@role_required(User.Role.HOD)
def hod_attendance_list(request):

    records = Attendance.objects.select_related(
        "student__user",
        "student__course",
        "subject"
    )

    rows = [
        (
            record.date,
            record.student.roll_number,
            record.student.user.get_full_name(),
            record.student.course.name,
            record.subject.name,
            "Present" if record.present else "Absent"
        )
        for record in records
    ]

    return render(request, "management/records.html", {
        "title": "Attendance Records",
        "headers": [
            "Date", "Roll Number", "Student",
            "Course", "Subject", "Status"
        ],
        "rows": rows,
    })


@role_required(User.Role.HOD)
def hod_result_list(request):

    results = Result.objects.select_related(
        "student__user",
        "subject"
    )

    rows = [
        (
            item.student.roll_number,
            item.student.user.get_full_name(),
            item.subject.name,
            item.examination,
            item.marks_obtained,
            item.maximum_marks
        )
        for item in results
    ]

    return render(request, "management/records.html", {
        "title": "Examination Results",
        "headers": [
            "Roll Number", "Student", "Subject",
            "Examination", "Marks", "Maximum Marks"
        ],
        "rows": rows,
    })



@role_required(User.Role.STAFF)
def staff_dashboard(request):

    profile = get_object_or_404(
        StaffProfile,
        user=request.user
    )

    subjects = profile.subjects.select_related("course")

    context = {
        "profile": profile,
        "subjects": subjects,

        "student_count": StudentProfile.objects.filter(
            course__in=subjects.values("course_id")
        ).distinct().count(),

        "pending_leaves": LeaveApplication.objects.filter(
            user=request.user,
            status=LeaveApplication.Status.PENDING
        ).count(),
    }

    return render(
        request,
        "management/staff_dashboard.html",
        context
    )


@role_required(User.Role.STAFF)
def take_attendance(request):

    profile = get_object_or_404(
        StaffProfile,
        user=request.user
    )

    subjects = profile.subjects.select_related("course")

    selected_subject = None
    students = StudentProfile.objects.none()

    selected_date = (
        request.GET.get("date")
        or request.POST.get("date")
        or ""
    )

    subject_id = (
        request.GET.get("subject")
        or request.POST.get("subject")
    )

    if subject_id:

        selected_subject = get_object_or_404(
            subjects,
            pk=subject_id
        )

        students = StudentProfile.objects.filter(
            course=selected_subject.course
        ).select_related("user")

    if request.method == "POST":

        attendance_date = parse_date(selected_date)

        if not selected_subject or not attendance_date:

            messages.error(request, "Select a valid subject and date.")

        else:

            present_ids = set(
                request.POST.getlist("present_students")
            )

            with transaction.atomic():

                for student in students:

                    Attendance.objects.update_or_create(
                        subject=selected_subject,
                        student=student,
                        date=attendance_date,

                        defaults={
                            "present": str(student.pk) in present_ids,
                            "recorded_by": request.user,
                        },
                    )

            messages.success(request, "Attendance saved.")

            return redirect(
                f"/staff/attendance/?subject={selected_subject.pk}"
                f"&date={attendance_date.isoformat()}"
            )

    return render(request, "management/take_attendance.html", {
        "subjects": subjects,
        "selected_subject": selected_subject,
        "students": students,
        "selected_date": selected_date,
    })


@role_required(User.Role.STAFF)
def add_result(request):

    profile = get_object_or_404(
        StaffProfile,
        user=request.user
    )

    form = ResultForm(
        request.POST or None,
        staff_profile=profile
    )

    if request.method == "POST" and form.is_valid():

        result = form.save(commit=False)
        result.added_by = request.user
        result.save()

        messages.success(request, "Result saved successfully.")

        return redirect("staff_dashboard")

    return render(request, "management/form.html", {
        "title": "Add Examination Result",
        "form": form,
        "help_text": "Select a subject and a student enrolled in its course.",
    })


@role_required(User.Role.STAFF)
def staff_leave(request):

    form = LeaveApplicationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        leave = form.save(commit=False)
        leave.user = request.user
        leave.save()

        messages.success(request, "Leave application submitted.")

        return redirect("staff_dashboard")

    return render(request, "management/form.html", {
        "title": "Apply for Leave",
        "form": form,
    })


@role_required(User.Role.STAFF)
def staff_feedback(request):

    form = FeedbackForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        item = form.save(commit=False)
        item.user = request.user
        item.save()

        messages.success(request, "Feedback submitted.")

        return redirect("staff_dashboard")

    return render(request, "management/form.html", {
        "title": "Send Feedback",
        "form": form,
    })



@role_required(User.Role.STUDENT)
def student_dashboard(request):

    profile = get_object_or_404(
        StudentProfile,
        user=request.user
    )

    attendance = Attendance.objects.filter(student=profile)

    total = attendance.count()
    present = attendance.filter(present=True).count()

    percentage = (
        round((present / total) * 100, 1)
        if total else 0
    )

    context = {
        "profile": profile,
        "total_attendance": total,
        "present_count": present,
        "attendance_percentage": percentage,

        "result_count": Result.objects.filter(
            student=profile
        ).count(),

        "pending_leaves": LeaveApplication.objects.filter(
            user=request.user,
            status=LeaveApplication.Status.PENDING
        ).count(),
    }

    return render(
        request,
        "management/student_dashboard.html",
        context
    )


@role_required(User.Role.STUDENT)
def student_attendance(request):

    profile = get_object_or_404(
        StudentProfile,
        user=request.user
    )

    records = Attendance.objects.filter(
        student=profile
    ).select_related("subject").order_by("-date")

    rows = [
        (
            item.date,
            item.subject.name,
            "Present" if item.present else "Absent"
        )
        for item in records
    ]

    return render(request, "management/records.html", {
        "title": "My Attendance",
        "headers": ["Date", "Subject", "Status"],
        "rows": rows,
    })


@role_required(User.Role.STUDENT)
def student_results(request):

    profile = get_object_or_404(
        StudentProfile,
        user=request.user
    )

    results = Result.objects.filter(
        student=profile
    ).select_related("subject")

    rows = [
        (
            item.subject.name,
            item.examination,
            item.marks_obtained,
            item.maximum_marks
        )
        for item in results
    ]

    return render(request, "management/records.html", {
        "title": "My Examination Results",
        "headers": [
            "Subject", "Examination", "Marks Obtained", "Maximum Marks"
        ],
        "rows": rows,
    })


@role_required(User.Role.STUDENT)
def student_leave(request):

    form = LeaveApplicationForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        leave = form.save(commit=False)
        leave.user = request.user
        leave.save()

        messages.success(request, "Leave application submitted.")

        return redirect("student_dashboard")

    return render(request, "management/form.html", {
        "title": "Apply for Leave",
        "form": form,
    })


@role_required(User.Role.STUDENT)
def student_feedback(request):

    form = FeedbackForm(request.POST or None)

    if request.method == "POST" and form.is_valid():

        item = form.save(commit=False)
        item.user = request.user
        item.save()

        messages.success(request, "Feedback submitted.")

        return redirect("student_dashboard")

    return render(request, "management/form.html", {
        "title": "Send Feedback",
        "form": form,
    })


@role_required(User.Role.STUDENT)
def student_leave_history(request):

    leaves = LeaveApplication.objects.filter(
        user=request.user
    )

    return render(request, "management/leave_list.html", {
        "title": "My Leave Applications",
        "leaves": leaves,
        "can_review": False,
    })

