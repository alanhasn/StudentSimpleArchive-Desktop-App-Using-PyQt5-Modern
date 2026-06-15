"""
tests/test_database.py
Unit tests for the DatabaseManager layer.

Run with:  python -m pytest tests/ -v
"""

import os
import tempfile
import pytest

from core.database import DatabaseManager, DatabaseError


@pytest.fixture
def tmp_db(tmp_path):
    """Provide a fresh in-memory-equivalent DB for each test."""
    db_path    = str(tmp_path / "test_main.db")
    admin_path = str(tmp_path / "test_admin.db")
    db = DatabaseManager(db_path=db_path, admin_db_path=admin_path)
    db.initialize()
    return db


# ── Auth ──────────────────────────────────────────────────────────────────────

class TestAuth:
    def test_default_admin_login(self, tmp_db):
        assert tmp_db.verify_login("admin", "admin123") is True

    def test_wrong_password(self, tmp_db):
        assert tmp_db.verify_login("admin", "wrong") is False

    def test_blank_credentials(self, tmp_db):
        assert tmp_db.verify_login("", "") is False

    def test_change_password(self, tmp_db):
        tmp_db.change_admin_password("admin", "newpass99")
        assert tmp_db.verify_login("admin", "newpass99") is True
        assert tmp_db.verify_login("admin", "admin123") is False


# ── Students ──────────────────────────────────────────────────────────────────

SAMPLE_STUDENT = {
    "name":            "Alan",
    "last_name":       "Hassan",
    "mother_name":     "Fatima",
    "father_name":     "Hassan",
    "email":           "alan@example.com",
    "phone_number":    "0912345678",
    "country":         "Syria",
    "city":            "Damascus",
    "region":          "Damascus",
    "age":             "25",
    "native_language": "Arabic",
    "health":          "Healthy",
    "gender":          "Male",
    "study":           "University",
    "birthday":        "1999-05-15",
    "martial_status":  "Single",
    "image_data":      "",
}


class TestStudents:
    def test_add_and_retrieve(self, tmp_db):
        sid = tmp_db.add_student(SAMPLE_STUDENT)
        assert sid > 0
        student = tmp_db.get_student_by_id(sid)
        assert student["name"] == "Alan"
        assert student["email"] == "alan@example.com"

    def test_get_all(self, tmp_db):
        tmp_db.add_student(SAMPLE_STUDENT)
        tmp_db.add_student({**SAMPLE_STUDENT, "name": "Bob", "email": "bob@x.com"})
        all_s = tmp_db.get_all_students()
        assert len(all_s) == 2

    def test_update(self, tmp_db):
        sid = tmp_db.add_student(SAMPLE_STUDENT)
        updated = {**SAMPLE_STUDENT, "city": "Aleppo"}
        tmp_db.update_student(sid, updated)
        student = tmp_db.get_student_by_id(sid)
        assert student["city"] == "Aleppo"

    def test_delete(self, tmp_db):
        sid = tmp_db.add_student(SAMPLE_STUDENT)
        tmp_db.delete_student(sid)
        assert tmp_db.get_student_by_id(sid) is None

    def test_search(self, tmp_db):
        tmp_db.add_student(SAMPLE_STUDENT)
        tmp_db.add_student({**SAMPLE_STUDENT, "name": "Zara", "email": "zara@x.com",
                            "country": "Turkey"})
        results = tmp_db.search_students("Alan")
        assert len(results) == 1
        assert results[0]["name"] == "Alan"

    def test_search_by_country(self, tmp_db):
        tmp_db.add_student(SAMPLE_STUDENT)
        tmp_db.add_student({**SAMPLE_STUDENT, "name": "Zara", "email": "z@x.com",
                            "country": "Turkey"})
        results = tmp_db.search_students("Turkey")
        assert len(results) == 1

    def test_invalid_email_rejected(self, tmp_db):
        with pytest.raises(DatabaseError):
            tmp_db.add_student({**SAMPLE_STUDENT, "email": "not-an-email"})

    def test_missing_name_rejected(self, tmp_db):
        with pytest.raises(DatabaseError):
            tmp_db.add_student({**SAMPLE_STUDENT, "name": ""})

    def test_duplicate_email_rejected(self, tmp_db):
        tmp_db.add_student(SAMPLE_STUDENT)
        with pytest.raises(Exception):
            tmp_db.add_student({**SAMPLE_STUDENT, "name": "Other"})


# ── Grades ────────────────────────────────────────────────────────────────────

SAMPLE_GRADE = {
    "name":          "Alan",
    "last_name":     "Hassan",
    "math_score":    "85",
    "a_plus_score":  "Good",
    "english_score": "90",
    "android_score": "Excellent",
    "python_score":  "95",
    "django_score":  "88",
    "sql_score":     "75",
    "server_score":  "70",
    "linux_score":   "80",
}


class TestGrades:
    def test_add_and_list(self, tmp_db):
        gid = tmp_db.add_grade(SAMPLE_GRADE)
        assert gid > 0
        grades = tmp_db.get_all_grades()
        assert len(grades) == 1
        assert grades[0]["python_score"] == "95"

    def test_update(self, tmp_db):
        gid = tmp_db.add_grade(SAMPLE_GRADE)
        tmp_db.update_grade(gid, {**SAMPLE_GRADE, "math_score": "100"})
        grades = tmp_db.get_all_grades()
        assert grades[0]["math_score"] == "100"

    def test_delete(self, tmp_db):
        gid = tmp_db.add_grade(SAMPLE_GRADE)
        tmp_db.delete_grade(gid)
        assert tmp_db.get_all_grades() == []

    def test_search(self, tmp_db):
        tmp_db.add_grade(SAMPLE_GRADE)
        tmp_db.add_grade({**SAMPLE_GRADE, "name": "Zara"})
        results = tmp_db.search_grades("Alan")
        assert len(results) == 1


# ── Stats ──────────────────────────────────────────────────────────────────────

class TestStats:
    def test_stats_empty(self, tmp_db):
        stats = tmp_db.get_stats()
        assert stats["students"] == 0
        assert stats["grades"] == 0
        assert stats["countries"] == 0

    def test_stats_with_data(self, tmp_db):
        tmp_db.add_student(SAMPLE_STUDENT)
        tmp_db.add_student({**SAMPLE_STUDENT, "name": "B", "email": "b@b.com",
                            "country": "Iraq"})
        tmp_db.add_grade(SAMPLE_GRADE)
        stats = tmp_db.get_stats()
        assert stats["students"] == 2
        assert stats["grades"] == 1
        assert stats["countries"] == 2


# ── Validators ────────────────────────────────────────────────────────────────

class TestValidators:
    def test_email_valid(self):
        from utils.validators import validate_email
        ok, err = validate_email("alan@example.com")
        assert ok and err is None

    def test_email_invalid(self):
        from utils.validators import validate_email
        ok, err = validate_email("not-an-email")
        assert not ok and err

    def test_email_empty_is_ok(self):
        from utils.validators import validate_email
        ok, _ = validate_email("")
        assert ok

    def test_age_valid(self):
        from utils.validators import validate_age
        ok, err = validate_age("22")
        assert ok

    def test_age_invalid(self):
        from utils.validators import validate_age
        ok, _ = validate_age("abc")
        assert not ok

    def test_age_out_of_range(self):
        from utils.validators import validate_age
        ok, _ = validate_age("200")
        assert not ok
