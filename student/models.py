from django.db import models


class Student(models.Model):
    """Student record stored in the database."""

    student_id = models.CharField(max_length=20, unique=True)
    name_kh = models.CharField(max_length=100)
    name_en = models.CharField(max_length=100)
    gender = models.CharField(max_length=10)
    date_of_birth = models.DateField()
    major = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    gpa = models.DecimalField(max_digits=3, decimal_places=2)
    phone = models.CharField(max_length=20)

    class Meta:
        ordering = ["student_id"]

    def __str__(self):
        return f"{self.student_id} - {self.name_en}"
```[cite: 6]

---

### ២. `views.py` (ប្រើ `Student` Model ទាំងស្រុង + Update + Delete)

```python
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
```[cite: 6, 8, 14]

---

### ៣. `urls.py`

```python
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
```[cite: 7]

---

### ៤. កែ `student_list.html` (ដាក់ប៊ូតុង Update និង Delete + ផ្ទៀងឈ្មោះ field តាម `models.py`)

ក្នុង `student_list.html` ប្អូនអាចកែផ្នែក `<thead>` និង `<tbody>` នៃតារាងឱ្យប្រើ `student.name_kh`, `student.name_en`, `student.province`, `student.phone` និងបន្ថែម column **សកម្មភាព** ដូចខាងក្រោម[cite: 6, 12]៖

```html
<thead>
    <tr>
        <th class="text-center" style="width: 65px;">ល.រ</th>
        <th>អត្តលេខ</th>
        <th>ឈ្មោះខ្មែរ</th>
        <th>ឈ្មោះឡាតាំង</th>
        <th class="text-center">ភេទ</th>
        <th>ថ្ងៃខែឆ្នាំកំណើត</th>
        <th>ជំនាញ</th>
        <th>រាជធានី/ខេត្ត</th>
        <th class="text-center">GPA</th>
        <th>លេខទូរស័ព្ទ</th>
        <th class="text-center">សកម្មភាព</th>
    </tr>
</thead>
<tbody>
    {% for student in students %}
    <tr>
        <td class="text-center text-muted fw-semibold">
            {{ students.start_index|add:forloop.counter0|intcomma }}
        </td>
        <td>
            <span class="student-id">{{ student.student_id }}</span>
        </td>
        <td class="fw-bold text-dark">
            {{ student.name_kh }}
        </td>
        <td class="text-secondary">
            {{ student.name_en }}
        </td>
        <td class="text-center">
            {% if student.gender == 'M' or student.gender == 'Male' or student.gender == 'ប្រុស' %}
                <span class="gender-badge gender-male">
                    <i class="fa-solid fa-mars me-1"></i> ប្រុស
                </span>
            {% elif student.gender == 'F' or student.gender == 'Female' or student.gender == 'ស្រី' %}
                <span class="gender-badge gender-female">
                    <i class="fa-solid fa-venus me-1"></i> ស្រី
                </span>
            {% else %}
                <span class="gender-badge gender-other">
                    {{ student.gender|default:"-" }}
                </span>
            {% endif %}
        </td>
        <td class="text-secondary small text-nowrap">
            <i class="fa-regular fa-calendar text-muted me-1"></i>
            {{ student.date_of_birth|date:"d-m-Y"|default:student.date_of_birth|default:"-" }}
        </td>
        <td>
            <span class="major-badge">{{ student.major|default:"-" }}</span>
        </td>
        <td class="text-secondary">
            <i class="fa-solid fa-location-dot text-muted me-1"></i>
            {{ student.province|default:"-" }}
        </td>
        <td class="text-center">
            {% if student.gpa >= 3.5 %}
                <span class="gpa-badge gpa-high">{{ student.gpa }}</span>
            {% elif student.gpa >= 3.0 %}
                <span class="gpa-badge gpa-good">{{ student.gpa }}</span>
            {% else %}
                <span class="gpa-badge gpa-low">{{ student.gpa }}</span>
            {% endif %}
        </td>
        <td class="text-secondary small text-nowrap">
            <i class="fa-solid fa-phone text-muted me-1"></i>
            {{ student.phone|default:"-" }}
        </td>
        <td class="text-center text-nowrap">
            <div class="d-inline-flex gap-1">
                <a href="{% url 'student_update' student.student_id %}"
                   class="btn btn-warning btn-sm rounded-2 px-2 py-1"
                   title="កែប្រែ">
                    <i class="fa-solid fa-pen-to-square"></i> Update
                </a>
                <form method="post"
                      action="{% url 'student_delete' student.student_id %}"
                      class="d-inline m-0"
                      onsubmit="return confirm('តើអ្នកប្រាកដទេថាចង់លុបនិស្សិត {{ student.student_id }}?');">
                    {% csrf_token %}
                    <button type="submit"
                            class="btn btn-danger btn-sm rounded-2 px-2 py-1"
                            title="លុប">
                        <i class="fa-solid fa-trash"></i> Delete
                    </button>
                </form>
            </div>
        </td>
    </tr>
    {% empty %}
    <tr>
        <td colspan="11">
            <div class="empty-state">
                <div class="empty-icon">
                    <i class="fa-solid fa-users"></i>
                </div>
                <h5 class="fw-bold text-dark">មិនទាន់មានទិន្នន័យនិស្សិតនៅក្នុង Database នៅឡើយទេ</h5>
                <p class="text-muted small mb-3">
                    សូមចុះឈ្មោះនិស្សិតថ្មី ឬបញ្ចូលទិន្នន័យចូល Database។
                </p>
                <a href="{% url 'student_register' %}" class="btn btn-primary btn-sm px-3 py-2 rounded-3">
                    <i class="fa-solid fa-user-plus me-1"></i> ចុះឈ្មោះនិស្សិតថ្មី
                </a>
            </div>
        </td>
    </tr>
    {% endfor %}
</tbody>
```[cite: 6, 12]

កុំភ្លេចបង្ហាញ Django `messages` នៅក្នុង `base.html` ឬក្នុង page content ផងដែរ ដើម្បីឱ្យឃើញសារជោគជ័យ/កំហុសពេល Register, Update, ឬ Delete[cite: 8, 11, 13]៖

```html
{% if messages %}
    {% for message in messages %}
        <div class="alert alert-{% if message.tags == 'error' %}danger{% else %}{{ message.tags }}{% endif %} alert-dismissible fade show rounded-3 small mb-3" role="alert">
            {{ message }}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        </div>
    {% endfor %}
{% endif %}