from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Question


class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        question = Question(pub_date=timezone.now() + timedelta(days=30))
        self.assertIs(question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        question = Question(pub_date=timezone.now() - timedelta(days=1, seconds=1))
        self.assertIs(question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        question = Question(pub_date=timezone.now() - timedelta(hours=23))
        self.assertIs(question.was_published_recently(), True)


def create_question(question_text, days):
    return Question.objects.create(
        question_text=question_text,
        pub_date=timezone.now() + timedelta(days=days),
    )


class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        question = create_question("Past question.", days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, question.question_text)
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_future_question(self):
        question = create_question("Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertNotContains(response, question.question_text)
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_question_and_past_question(self):
        past = create_question("Past question.", days=-30)
        future = create_question("Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, past.question_text)
        self.assertNotContains(response, future.question_text)
        self.assertQuerySetEqual(response.context["latest_question_list"], [past])

    def test_latest_five_questions_ordered_by_publication_date(self):
        questions = {
            day: create_question(f"Question from day {day}.", days=day)
            for day in (-3, -6, -1, -5, -2, -4)
        }
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [questions[day] for day in (-1, -2, -3, -4, -5)],
        )


class QuestionDetailViewTests(TestCase):
    def test_future_question_returns_404(self):
        question = create_question("Future question.", days=5)
        response = self.client.get(reverse("polls:detail", args=(question.pk,)))
        self.assertEqual(response.status_code, 404)

    def test_past_question_is_displayed(self):
        question = create_question("Past question.", days=-5)
        response = self.client.get(reverse("polls:detail", args=(question.pk,)))
        self.assertContains(response, question.question_text)
