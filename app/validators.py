import re

def validate_student_no(student_no):
    student_no = student_no.strip()
    if not student_no:
        return False, "Öğrenci numarası boş bırakılamaz!"
    if not student_no.isdigit():
        return False, "Öğrenci numarası sadece rakamlardan oluşmalıdır!"
    if len(student_no) < 4 or len(student_no) > 15:
        return False, "Öğrenci numarası 4 ile 15 hane arasında olmalıdır!"
    return True, student_no


# دالة للتحقق من صحة اسم أو كنية الطالب
def validate_person_name(name, field_label="Ad"):
    # إزالة الفراغات الزائدة من البداية والنهاية
    name = name.strip()
    # التأكد من أن الحقل غير فارغ
    if not name:
        return False, f"{field_label} alanı boş bırakılamaz!"
    # التأكد من أن الاسم لا يقل عن حرفين
    if len(name) < 2:
        return False, f"{field_label} en az 2 karakter olmalıdır!"
    # السماح بالحروف التركية والإنجليزية والمسافات فقط (ومنع علامات التنصيص والأرقام والرموز)
    if not re.match(r"^[a-zA-ZçğıöşüÇĞİÖŞÜ\s]+$", name):
        return False, f"{field_label} sadece harf içermelidir (özel karakter veya tırnak kullanılamaz)!"
    # تنسيق الاسم ليبدا بحرف كبير تلقائياً
    formatted_name = " ".join(word.capitalize() for word in name.split())
    return True, formatted_name


# دالة للتحقق من صحة كود المادة
def validate_course_code(code):
    # إزالة الفراغات وتحويل الكود إلى أحرف كبيرة تلقائياً
    code = code.strip().upper()
    # التأكد من أن الكود غير فارغ
    if not code:
        return False, "Ders kodu boş bırakılamaz!"
    # السماح بالحروف الإنجليزية والأرقام والشرطة فقط (مثل BLM101 أو MAT-202)
    if not re.match(r"^[A-Z0-9\-]+$", code):
        return False, "Ders kodu sadece harf, rakam ve tire (-) içerebilir!"
    if len(code) < 2 or len(code) > 15:
        return False, "Ders kodu 2 ile 15 karakter arasında olmalıdır!"
    return True, code


# دالة للتحقق من صحة اسم المادة
def validate_course_name(name):
    # إزالة الفراغات الزائدة
    name = name.strip()
    # التأكد من أن اسم المادة غير فارغ
    if not name:
        return False, "Ders adı boş bırakılamaz!"
    # التأكد من أن الطول لا يقل عن 3 أحرف
    if len(name) < 3:
        return False, "Ders adı en az 3 karakter olmalıdır!"
    # السماح بالحروف والأرقام والمسافات والأقواس والشرطة، ومنع علامات التنصيص والرموز الغريبة
    if not re.match(r"^[a-zA-Z0-9çğıöşüÇĞİÖŞÜ\s\-\(\)&]+$", name):
        return False, "Ders adı geçersiz karakter veya tırnak işareti içeremez!"
    return True, name