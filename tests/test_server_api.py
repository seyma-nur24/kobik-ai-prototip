"""Repeatable local API smoke tests. Evaluation loads the existing model locally."""
import json
import os
import socket
import subprocess
import sys
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class LocalServerApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.port = free_port()
        cls.base = f"http://127.0.0.1:{cls.port}"
        env = os.environ.copy()
        env["KOBIK_PORT"] = str(cls.port)
        cls.process = subprocess.Popen(
            [sys.executable, "app/server.py"], cwd=ROOT, env=env,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        deadline = time.time() + 30
        while time.time() < deadline:
            if cls.process.poll() is not None:
                raise RuntimeError("Yerel sunucu testler başlamadan kapandı.")
            try:
                with urlopen(cls.base + "/api/health", timeout=1):
                    break
            except Exception:
                time.sleep(0.25)
        else:
            cls.process.terminate()
            raise TimeoutError("Yerel API 30 saniyede başlamadı.")

    @classmethod
    def tearDownClass(cls):
        cls.process.terminate()
        try:
            cls.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.process.kill()
            cls.process.wait(timeout=5)

    def request_json(self, path, payload=None):
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(self.base + path, data=data, headers={"Content-Type": "application/json"})
        try:
            with urlopen(request, timeout=180) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_home_and_clear_controls(self):
        with urlopen(self.base + "/", timeout=5) as response:
            html = response.read().decode("utf-8")
        self.assertIn('id="clear"', html)
        self.assertIn("Alanları temizle", html)
        self.assertIn("cvPreview", html)
        self.assertIn("$('clear').onclick", html)

    def test_health_and_occupation_list(self):
        status, health = self.request_json("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["status"], "ok")
        self.assertTrue(health["model_file_available"])
        self.assertTrue(health["local_only"])
        with urlopen(self.base + "/api/occupations", timeout=30) as response:
            occupations = json.loads(response.read().decode("utf-8"))["occupations"]
        self.assertGreater(len(occupations), 0)

    def test_question_selection_and_input_validation(self):
        status, error = self.request_json("/api/questions", {"role": ""})
        self.assertEqual(status, 400)
        self.assertIn("error", error)
        status, result = self.request_json("/api/questions", {"role": "KOBİK API test pozisyonu"})
        self.assertEqual(status, 200)
        self.assertEqual(len(result["questions"]), 5)
        self.assertTrue(result["questions"][0]["question"])

    def test_cv_text_preview_is_not_persisted(self):
        boundary = "----KobikTestBoundary"
        body = (
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="file"; filename="test_cv.txt"\r\n'
            "Content-Type: text/plain; charset=utf-8\r\n\r\n"
            "Yerel CV test metni.\r\n"
            f"--{boundary}--\r\n"
        ).encode("utf-8")
        request = Request(self.base + "/api/cv", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
        self.assertIn("Yerel CV test metni", result["text"])
        self.assertFalse(result["stored"])

    def test_answer_validation_and_model_evaluation(self):
        status, error = self.request_json("/api/evaluate", {"question": "Test?", "answer": "kısa"})
        self.assertEqual(status, 400)
        status, result = self.request_json("/api/evaluate", {
            "question": "Bir ekip sorununu nasıl çözersiniz?",
            "answer": "Önce ekip arkadaşımı dinler, sorunun kaynağını belirler ve uygulanabilir bir çözüm öneririm. Sonucu takip ederim.",
        })
        self.assertEqual(status, 200)
        self.assertIn(result["label"], {"weak", "average", "excellent"})
        self.assertIn(result["score"], {1, 2, 3})
        self.assertTrue(result["feedback"])


if __name__ == "__main__":
    unittest.main()
