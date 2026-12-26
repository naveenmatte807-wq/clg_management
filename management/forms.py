from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password

from .models import (
    Course, Subject, StaffProfile, StudentProfile,
    Result, LeaveApplication, Feedback
)

User = get_user_model()


class StudentCreateForm(forms.Form):

    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    roll_number = forms.CharField(max_length=30)
    course = forms.ModelChoiceField(queryset=Course.objects.all())
    admission_year = forms.IntegerField(min_value=2000, max_value=2100)

    def clean_username(self):
        value = self.cleaned_data["username"]

        if User.objects.filter(username=value).exists():
            raise forms.ValidationError("Username already exists.")

        return value

    def clean_password(self):
        value = self.cleaned_data["password"]
        validate_password(value)
        return value

    def clean_roll_number(self):
        value = self.cleaned_data["roll_number"]

        if StudentProfile.objects.filter(roll_number=value).exists():
            raise forms.ValidationError("Roll number already exists.")

        return value


class StaffCreateForm(forms.Form):

    username = forms.CharField(max_length=150)
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150, required=False)
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)
    department = forms.CharField(max_length=120)

    def clean_username(self):
        value = self.cleaned_data["username"]

        if User.objects.filter(username=value).exists():
            raise forms.ValidationError("Username already exists.")

        return value

    def clean_password(self):
        value = self.cleaned_data["password"]
        validate_password(value)
        return value


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course
        fields = ["name", "code"]


class SubjectForm(forms.ModelForm):

    class Meta:
        model = Subject
        fields = ["name", "code", "course", "staff"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["staff"].queryset = (
            StaffProfile.objects.select_related("user").all()
        )

        self.fields["staff"].required = False


class ResultForm(forms.ModelForm):

    class Meta:
        model = Result
        fields = [
            "student", "subject", "examination",
            "marks_obtained", "maximum_marks"
        ]

        widgets = {
            "marks_obtained": forms.NumberInput(
                attrs={"step": "0.01", "min": "0"}
            ),
            "maximum_marks": forms.NumberInput(
                attrs={"step": "0.01", "min": "0.01"}
            ),
        }

    def __init__(self, *args, staff_profile=None, **kwargs):
        super().__init__(*args, **kwargs)

        subjects = Subject.objects.all()

        if staff_profile is not None:
            subjects = subjects.filter(staff=staff_profile)

        self.fields["subject"].queryset = subjects.select_related("course")

        course_ids = subjects.values_list("course_id", flat=True)

        self.fields["student"].queryset = StudentProfile.objects.filter(
            course_id__in=course_ids
        ).select_related("user")

    def clean(self):
        cleaned = super().clean()

        student = cleaned.get("student")
        subject = cleaned.get("subject")
        obtained = cleaned.get("marks_obtained")
        maximum = cleaned.get("maximum_marks")

        if student and subject and student.course_id != subject.course_id:
            self.add_error(
                "student",
                "Student does not belong to the selected subject's course."
            )

        if maximum is not None and maximum <= 0:
            self.add_error("maximum_marks", "Maximum marks must be positive.")

        if obtained is not None and maximum is not None and obtained > maximum:
            self.add_error(
                "marks_obtained",
                "Marks cannot exceed maximum marks."
            )

        return cleaned


class LeaveApplicationForm(forms.ModelForm):

    class Meta:
        model = LeaveApplication

        fields = ["start_date", "end_date", "reason"]

        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        cleaned = super().clean()

        start = cleaned.get("start_date")
        end = cleaned.get("end_date")

        if start and end and end < start:
            self.add_error("end_date", "Invalid leave date range.")

        return cleaned


class FeedbackForm(forms.ModelForm):

    class Meta:
        model = Feedback
        fields = ["message"]


class FeedbackReplyForm(forms.ModelForm):

    class Meta:
        model = Feedback
        fields = ["response"]