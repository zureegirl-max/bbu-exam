from datetime import date
from decimal import Decimal, InvalidOperation
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Student


def _build_page_range(paginator, current_page):
    num_pages = paginator.num_pages
    if num_pages <= 7:
        return list(range(1, num_pages + 1))

    pages = [1]
    start = max(2, current_page - 1)
    end = min(num_pages - 1, current_page + 1)

    if start > 2:
        pages.append("…")
    pages.extend(range(start, end + 1))
    if end < num_pages - 1:
        pages.append("…")
    pages.append(num_pages)
    return pages


def _parse_gpa(raw_value: str) -> Decimal:
    raw = (raw_value or "").strip()
    if not raw:
        return Decimal("0.00")
    try:
        return Decimal(raw)
    except InvalidOperation:
        return Decimal("0.00")


def _parse_dob(raw_value: str):
    raw = (raw_value or "").strip()
    if not raw:
        return None
    try:
        return date.fromisoformat(raw)
    except ValueError:
        return None


@login_required
def home(request):
    total_students = Student.objects.count()
    return render(request, "home.html", {
        "total_students": total_students,
    })


@login_required
def student_list(request):
    all_students = Student.objects.all()

    try:
        per_page = int(request.GET.get("per_page", 25))
    except ValueError:
        per_page = 25
    if per_page not in (25, 50, 100, 200):
        per_page = 25

    paginator = Paginator(all_students, per_page)
    page_number = request.GET.get("page", 1)
    students_page = paginator.get_page(page_number)

    return render(request, "student/student_list.html", {
        "students": students_page,
        "paginator": paginator,
        "page_range": _build_page_range(paginator, students_page.number),
        "per_page": per_page,
        "total_students": paginator.count,
    })


@login_required
def student_register(request):
    submitted_student = None

    if request.method == "POST":
        student_id = request.POST.get("student_id", "").strip()
        name_kh = request.POST.get("name_kh", "").strip()
        name_en = request.POST.get("name_en", "").strip()
        gender = request.POST.get("gender", "").strip()
        dob = _parse_dob(request.POST.get("date_of_birth", ""))
        major = request.POST.get("major", "").strip()
        province = request.POST.get("province", "").strip()
        gpa = _parse_gpa(request.POST.get("gpa", ""))
        phone = request.POST.get("phone", "").strip()

        if dob is None:
            messages.error(request, "សូមបញ្ចូលថ្ងៃខែឆ្នាំកំណើតឱ្យត្រឹមត្រូវ។")
        else:
            try:
                submitted_student = Student.objects.create(
                    student_id=student_id,
                    name_kh=name_kh,
                    name_en=name_en,
                    gender=gender,
                    date_of_birth=dob,
                    major=major,
                    province=province,
                    gpa=gpa,
                    phone=phone,
                )
                messages.success(
                    request,
                    f"បានរក្សាទុកនិស្សិត {student_id} ចូលក្នុង Database រួចរាល់។",
                )
            except IntegrityError:
                messages.error(
                    request,
                    f"អត្តលេខនិស្សិត {student_id} មានរួចហើយក្នុង Database។",
                )

    return render(request, "student/register.html", {
        "submitted_student": submitted_student,
    })


@login_required
def student_update(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)

    if request.method == "POST":
        new_student_id = request.POST.get("student_id", student.student_id).strip()
        name_kh = request.POST.get("name_kh", "").strip()
        name_en = request.POST.get("name_en", "").strip()
        gender = request.POST.get("gender", "").strip()
        dob = _parse_dob(request.POST.get("date_of_birth", ""))
        major = request.POST.get("major", "").strip()
        province = request.POST.get("province", "").strip()
        gpa = _parse_gpa(request.POST.get("gpa", ""))
        phone = request.POST.get("phone", "").strip()

        if dob is None:
            messages.error(request, "សូមបញ្ចូលថ្ងៃខែឆ្នាំកំណើតឱ្យត្រឹមត្រូវ។")
        else:
            try:
                student.student_id = new_student_id
                student.name_kh = name_kh
                student.name_en = name_en
                student.gender = gender
                student.date_of_birth = dob
                student.major = major
                student.province = province
                student.gpa = gpa
                student.phone = phone
                student.save()
                messages.success(
                    request,
                    f"បានកែប្រែព័ត៌មាននិស្សិត {student.student_id} រួចរាល់។",
                )
                return redirect("student_list")
            except IntegrityError:
                messages.error(
                    request,
                    f"អត្តលេខ {new_student_id} កំពុងប្រើដោយនិស្សិតផ្សេង។",
                )

    return render(request, "student/update.html", {
        "student": student,
    })


@require_POST
@login_required
def student_delete(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    student.delete()
    messages.success(request, f"បានលុបនិស្សិត {student_id} ចេញពី Database រួចរាល់។")
    return redirect("student_list")


def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"ស្វាគមន៍ {user.username}! បានចូលប្រើប្រព័ន្ធជោគជ័យ។")
            next_url = request.GET.get("next") or "home"
            return redirect(next_url)
        messages.error(request, "ឈ្មោះអ្នកប្រើប្រាស់ ឬពាក្យសម្ងាត់មិនត្រឹមត្រូវទេ។")
    else:
        form = AuthenticationForm(request)

    return render(request, "registration/login.html", {"form": form})


def user_signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"បង្កើតគណនី {user.username} រួចរាល់!")
            return redirect("home")
        messages.error(request, "សូមពិនិត្យព័ត៌មានដែលបានបញ្ចូលម្តងទៀត។")
    else:
        form = UserCreationForm()

    return render(request, "registration/signup.html", {"form": form})


@require_POST
def user_logout(request):
    logout(request)
    messages.info(request, "អ្នកបានចាកចេញពីប្រព័ន្ធ (Signed out)។")
    return redirect("login")