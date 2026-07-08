from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from academics.models import SchoolClass, Student, Subject, TeacherAssignment


class AcademicsApiTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@example.com",
            password="password",
            name="Admin User",
            role=User.Roles.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.teacher = User.objects.create_user(
            email="teacher@example.com",
            password="password",
            name="Mr Mensah",
            role=User.Roles.TEACHER,
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_admin_can_create_class_subject_student_and_assignment(self):
        self.authenticate(self.admin)

        class_response = self.client.post(
            reverse("admin-classes-list"),
            {"name": "Form 1A"},
            format="json",
        )
        self.assertEqual(class_response.status_code, status.HTTP_201_CREATED)

        subject_response = self.client.post(
            reverse("admin-subjects-list"),
            {"name": "Mathematics"},
            format="json",
        )
        self.assertEqual(subject_response.status_code, status.HTTP_201_CREATED)

        student_response = self.client.post(
            reverse("admin-students-list"),
            {
                "student_id": "shs001",
                "full_name": "Kwame Mensah",
                "school_class": class_response.data["id"],
            },
            format="json",
        )
        self.assertEqual(student_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(student_response.data["student_id"], "SHS001")

        assignment_response = self.client.post(
            reverse("admin-teacher-assignments-list"),
            {
                "teacher": self.teacher.id,
                "school_class": class_response.data["id"],
                "subject": subject_response.data["id"],
            },
            format="json",
        )
        self.assertEqual(assignment_response.status_code, status.HTTP_201_CREATED)

    def test_teacher_cannot_access_admin_classes_endpoint(self):
        self.authenticate(self.teacher)

        response = self.client.get(reverse("admin-classes-list"))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_teacher_sees_only_own_assignments(self):
        other_teacher = User.objects.create_user(
            email="other@example.com",
            password="password",
            name="Other Teacher",
            role=User.Roles.TEACHER,
        )
        school_class = SchoolClass.objects.create(name="Form 1A")
        subject = Subject.objects.create(name="Mathematics")
        other_subject = Subject.objects.create(name="English")
        TeacherAssignment.objects.create(
            teacher=self.teacher,
            school_class=school_class,
            subject=subject,
        )
        TeacherAssignment.objects.create(
            teacher=other_teacher,
            school_class=school_class,
            subject=other_subject,
        )

        self.authenticate(self.teacher)
        response = self.client.get(reverse("teacher-assignments-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["subject_name"], "Mathematics")

    def test_teacher_sees_students_only_in_assigned_classes(self):
        assigned_class = SchoolClass.objects.create(name="Form 1A")
        unassigned_class = SchoolClass.objects.create(name="Form 2A")
        subject = Subject.objects.create(name="Mathematics")
        TeacherAssignment.objects.create(
            teacher=self.teacher,
            school_class=assigned_class,
            subject=subject,
        )
        assigned_student = Student.objects.create(
            student_id="SHS001",
            full_name="Kwame Mensah",
            school_class=assigned_class,
        )
        Student.objects.create(
            student_id="SHS002",
            full_name="Ama Owusu",
            school_class=unassigned_class,
        )

        self.authenticate(self.teacher)
        response = self.client.get(reverse("teacher-students-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["student_id"], assigned_student.student_id)

    def test_admin_can_update_and_delete_assignment(self):
        self.authenticate(self.admin)
        school_class = SchoolClass.objects.create(name="Form 1A")
        subject = Subject.objects.create(name="Mathematics")
        english = Subject.objects.create(name="English")
        assignment = TeacherAssignment.objects.create(
            teacher=self.teacher,
            school_class=school_class,
            subject=subject,
        )

        update_response = self.client.patch(
            reverse("admin-teacher-assignments-detail", args=[assignment.id]),
            {"subject": english.id},
            format="json",
        )
        self.assertEqual(update_response.status_code, status.HTTP_200_OK)
        self.assertEqual(update_response.data["subject_name"], "English")

        delete_response = self.client.delete(
            reverse("admin-teacher-assignments-detail", args=[assignment.id])
        )
        self.assertEqual(delete_response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(TeacherAssignment.objects.filter(id=assignment.id).exists())
