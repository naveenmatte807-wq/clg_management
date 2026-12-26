from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone

from management.models import (
    Course,
    StaffProfile,
    StudentProfile,
    Subject,
    Attendance,
    Result,
)

User = get_user_model()


class Command(BaseCommand):

    help = "Create sample college management data."

    def handle(self, *args, **options):

        course, _ = Course.objects.get_or_create(
            code="BCA",
            defaults={
                "name": "Bachelor of Computer Applications"
            }
        )

        hod, created = User.objects.get_or_create(
            username="hod",
            defaults={
                "first_name": "Harsh",
                "last_name": "Mehta",
                "email": "hod@example.com",
                "role": User.Role.HOD,
            }
        )

        if created:
            hod.set_password("HOD@12345")
            hod.save()
        else:
            hod.role = User.Role.HOD
            hod.save(update_fields=["role"])

        staff, created = User.objects.get_or_create(
            username="staff1",
            defaults={
                "first_name": "Asha",
                "last_name": "Sharma",
                "email": "asha@example.com",
                "role": User.Role.STAFF,
            }
        )

        if created:
            staff.set_password("Staff@12345")
            staff.save()
        else:
            staff.role = User.Role.STAFF
            staff.save(update_fields=["role"])

        staff_profile, _ = StaffProfile.objects.get_or_create(
            user=staff,
            defaults={"department": "Computer Science"}
        )

        student, created = User.objects.get_or_create(
            username="student1",
            defaults={
                "first_name": "Riya",
                "last_name": "Verma",
                "email": "riya@example.com",
                "role": User.Role.STUDENT,
            }
        )

        if created:
            student.set_password("Student@12345")
            student.save()
        else:
            student.role = User.Role.STUDENT
            student.save(update_fields=["role"])

        student_profile, _ = StudentProfile.objects.get_or_create(
            user=student,
            defaults={
                "roll_number": "BCA001",
                "course": course,
                "admission_year": timezone.localdate().year,
            }
        )

        subject, _ = Subject.objects.get_or_create(
            code="BCA101",
            defaults={
                "name": "Programming Fundamentals",
                "course": course,
                "staff": staff_profile,
            }
        )

        if subject.staff_id is None:
            subject.staff = staff_profile
            subject.save(update_fields=["staff"])

        Attendance.objects.get_or_create(
            subject=subject,
            student=student_profile,
            date=timezone.localdate(),
            defaults={
                "present": True,
                "recorded_by": staff,
            }
        )

        Result.objects.get_or_create(
            student=student_profile,
            subject=subject,
            examination="Unit Test 1",
            defaults={
                "marks_obtained": 42,
                "maximum_marks": 50,
                "added_by": staff,
            }
        )

        self.stdout.write(
            self.style.SUCCESS("Demo data created successfully.")
        )

        self.stdout.write("HOD: hod / HOD@12345")
        self.stdout.write("Staff: staff1 / Staff@12345")
        self.stdout.write("Student: student1 / Student@12345")