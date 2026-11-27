# BBU Midterm – Django Student Information

## Run it (about 2 minutes)

```bash
pip install django
python manage.py migrate            # creates db.sqlite3 and the Student table
python import_students.py           # imports data/students.csv
python manage.py runserver
```

Open http://127.0.0.1:8000/ (home, shows total students) and
http://127.0.0.1:8000/students/ (paginated table, 50 per page).

## How it maps to the exam tasks

| Task | Where |
|------|-------|
| 1. Project + app | `midterm_project/`, `student/` (registered in `INSTALLED_APPS`) |
| 2. Model + migration | `student/models.py`, `student/migrations/0001_initial.py` |
| 3. CSV import script | `import_students.py` (csv.DictReader, Decimal for gpa, bulk_create in batches) |
| 4. URLs | `midterm_project/urls.py`, `student/urls.py` (names `home`, `student_list`) |
| 5. Templates | `templates/` (set in `TEMPLATES['DIRS']`) |
| 6. Verify | views in `student/views.py` |

## Notes

- The Model fields are `student_id, name_kh, name_en, gender, date_of_birth, major, province, gpa, phone`.
  If the real students.csv uses different column names, change them in
  `models.py` and `row_to_student()` in `import_students.py`, then run
  `python manage.py makemigrations` (delete `0001_initial.py` and `db.sqlite3` first).
- If you were given your own base.html / home.html / student_list.html, copy them
  into `templates/` and check the variable names they use. Views pass
  `total_students`, `students` and `page_obj`.
- `generate_big_csv.py` creates a 10M-row test file if you need one.
