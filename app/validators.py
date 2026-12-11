import re


def _turkish_capitalize(word: str) -> str:
    """Capitalize a word while respecting Turkish dotted/dotless I rules."""
    if not word:
        return ""
    first = "İ" if word[0] == "i" else ("I" if word[0] == "ı" else word[0].upper())
    rest = word[1:].replace("I", "ı").replace("İ", "i").lower()
    return first + rest


def validate_student_no(student_no: str) -> tuple[bool, str]:
    """Validate that a student number contains 4 to 15 digits."""
    student_no = student_no.strip()
    if not student_no:
        return False, "Öğrenci numarası boş bırakılamaz!"
    if not student_no.isdigit():
        return False, "Öğrenci numarası sadece rakamlardan oluşmalıdır!"
    if len(student_no) < 4 or len(student_no) > 15:
        return False, "Öğrenci numarası 4 ile 15 hane arasında olmalıdır!"
    return True, student_no


def validate_person_name(name: str, field_label: str = "Ad") -> tuple[bool, str]:
    """Validate and title-case a student's first or last name."""
    name = name.strip()
    if not name:
        return False, f"{field_label} alanı boş bırakılamaz!"
    if len(name) < 2:
        return False, f"{field_label} en az 2 karakter olmalıdır!"
    if not re.match(r"^[a-zA-ZçğıöşüÇĞİÖŞÜ\s]+$", name):
        return False, f"{field_label} sadece harf içermelidir (özel karakter veya tırnak kullanılamaz)!"
    formatted_name = " ".join(_turkish_capitalize(word) for word in name.split())
    return True, formatted_name


def validate_course_code(code: str) -> tuple[bool, str]:
    """Validate and uppercase a course code (2-15 alphanumeric/hyphen characters)."""
    code = code.strip().upper()
    if not code:
        return False, "Ders kodu boş bırakılamaz!"
    if not re.match(r"^[A-Z0-9\-]+$", code):
        return False, "Ders kodu sadece harf, rakam ve tire (-) içerebilir!"
    if len(code) < 2 or len(code) > 15:
        return False, "Ders kodu 2 ile 15 karakter arasında olmalıdır!"
    return True, code


def validate_course_name(name: str) -> tuple[bool, str]:
    """Validate a course name (minimum 3 allowed characters)."""
    name = name.strip()
    if not name:
        return False, "Ders adı boş bırakılamaz!"
    if len(name) < 3:
        return False, "Ders adı en az 3 karakter olmalıdır!"
    if not re.match(r"^[a-zA-Z0-9çğıöşüÇĞİÖŞÜ\s\-\(\)&]+$", name):
        return False, "Ders adı geçersiz karakter veya tırnak işareti içeremez!"
    return True, name
