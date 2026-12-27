from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task

User = get_user_model()


class TaskManagerTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            username="alice", email="alice@example.com", password="Password123!"
        )
        self.user_b = User.objects.create_user(
            username="bob", email="bob@example.com", password="Password123!"
        )
        self.task_a = Task.objects.create(
            user=self.user_a,
            title="Alice Private Task",
            description="Only Alice should see this.",
            priority=Task.PRIORITY_HIGH,
        )
        self.task_b = Task.objects.create(
            user=self.user_b,
            title="Bob Private Task",
            description="Only Bob should see this.",
            priority=Task.PRIORITY_LOW,
        )

    def test_anonymous_user_redirected_to_login(self):
        resp = self.client.get(reverse("tasks:task_list"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/accounts/login/", resp.url)

    def test_user_only_sees_own_tasks(self):
        self.client.force_login(self.user_a)
        resp = self.client.get(reverse("tasks:task_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Alice Private Task")
        self.assertNotContains(resp, "Bob Private Task")

    def test_user_cannot_edit_toggle_or_delete_other_users_task(self):
        self.client.force_login(self.user_a)
        self.assertEqual(
            self.client.get(
                reverse("tasks:task_update", kwargs={"pk": self.task_b.pk})
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("tasks:task_toggle", kwargs={"pk": self.task_b.pk})
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(
                reverse("tasks:task_delete", kwargs={"pk": self.task_b.pk})
            ).status_code,
            404,
        )
        self.assertTrue(Task.objects.filter(pk=self.task_b.pk).exists())

    def test_user_can_create_edit_toggle_and_delete_own_task(self):
        self.client.force_login(self.user_a)

        # Create
        create_resp = self.client.post(
            reverse("tasks:task_create"),
            {
                "title": "Learn DRF",
                "description": "Build REST endpoints",
                "priority": Task.PRIORITY_HIGH,
                "due_date": "2026-12-31",
            },
        )
        self.assertEqual(create_resp.status_code, 302)
        created_task = Task.objects.get(title="Learn DRF", user=self.user_a)
        self.assertFalse(created_task.is_completed)

        # Mark done (toggle)
        toggle_resp = self.client.post(
            reverse("tasks:task_toggle", kwargs={"pk": created_task.pk})
        )
        self.assertEqual(toggle_resp.status_code, 302)
        created_task.refresh_from_db()
        self.assertTrue(created_task.is_completed)
        self.assertIsNotNone(created_task.completed_at)

        # Edit
        edit_resp = self.client.post(
            reverse("tasks:task_update", kwargs={"pk": created_task.pk}),
            {
                "title": "Learn DRF Updated",
                "description": "Updated notes",
                "priority": Task.PRIORITY_MEDIUM,
                "is_completed": True,
            },
        )
        self.assertEqual(edit_resp.status_code, 302)
        created_task.refresh_from_db()
        self.assertEqual(created_task.title, "Learn DRF Updated")

        # Delete
        del_resp = self.client.post(
            reverse("tasks:task_delete", kwargs={"pk": created_task.pk})
        )
        self.assertEqual(del_resp.status_code, 302)
        self.assertFalse(Task.objects.filter(pk=created_task.pk).exists())

    def test_user_registration_creates_account_and_logs_in(self):
        resp = self.client.post(
            reverse("tasks:register"),
            {
                "username": "charlie",
                "first_name": "Charlie",
                "last_name": "Dev",
                "email": "charlie@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username="charlie").exists())
