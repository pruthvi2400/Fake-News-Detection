import unittest
from unittest.mock import patch

from app import app


class AppTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.article = "The government published its annual report on education and public spending today."

    def test_home(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_invalid(self):
        for data in ({}, {"news": " "}, {"news": "x" * 30001},
                     {"news": "qzxqqxx " * 12}):
            self.assertEqual(self.client.post("/", data=data).status_code, 400)

    def test_prediction(self):
        response = self.client.post("/", data={"news": self.article + "<script>"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"&lt;script&gt;", response.data)
        self.assertEqual(response.data.count(b'<b class="v'), 4)

    @patch("app.predict")
    def test_vote(self, predict):
        for n, expected in enumerate([b"Leans fake", b"Leans fake", b"Even split",
                                      b"Leans real", b"Leans real"]):
            predict.return_value = {str(i): int(i < n) for i in range(4)}
            self.assertIn(expected, self.client.post("/", data={"news": self.article}).data)
