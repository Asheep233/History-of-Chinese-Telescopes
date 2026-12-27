import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from email.message import Message
from urllib.error import HTTPError

from hre.http_probe import run_probe, ROBOTS, SAMPLE


class Response(io.BytesIO):
    def __init__(self, content, content_type):
        super().__init__(content)
        self.status = 200
        self.headers = Message()
        self.headers["Content-Type"] = content_type


class Opener:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.urls = []

    def open(self, req, timeout):
        self.urls.append(req.full_url)
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


class HttpProbeTests(unittest.TestCase):
    def test_serial_repeat_single_blob(self):
        html = b"<html><title>test</title><p>Example synthetic page.</p></html>"
        fake = Opener([Response(b"User-agent: *\nDisallow: /deny\n","text/plain"),
                       Response(html,"text/html"), Response(html,"text/html")])
        intervals = []
        with TemporaryDirectory() as root:
            result = run_probe(Path(root), opener=fake, sleep=intervals.append)
            self.assertEqual(fake.urls, [ROBOTS,SAMPLE,SAMPLE])
            self.assertEqual(intervals, [2,2])
            self.assertEqual(result["db_versions"],1)
            self.assertTrue(result["identical_repeat"])
            self.assertEqual(len(list((Path(root)/"blobs").glob("*/*"))),1)

    def test_robot_denies_before_html(self):
        fake = Opener([Response(b"User-agent: *\nDisallow: /html\n","text/plain")])
        with TemporaryDirectory() as root:
            result = run_probe(Path(root), opener=fake)
            self.assertEqual(result["result"],"stopped_policy_or_interval")
            self.assertEqual(fake.urls,[ROBOTS])

    def test_429_does_not_retry(self):
        headers = Message()
        headers["Retry-After"] = "12"
        fake = Opener([Response(b"User-agent: *\nDisallow: /deny\n","text/plain"),
                       HTTPError(SAMPLE,429,"Too Many Requests",headers,io.BytesIO(b"stop"))])
        with TemporaryDirectory() as root:
            result=run_probe(Path(root),opener=fake,sleep=lambda delay: None)
            self.assertEqual(fake.urls,[ROBOTS,SAMPLE])
            self.assertEqual(result["verified_html_responses"],0)
            self.assertEqual(result["requests"][-1]["retry_after"],"12")

    def test_unexpected_redirect_not_followed(self):
        headers = Message()
        headers["Location"] = "https://not-allowed.invalid/"
        fake = Opener([HTTPError(ROBOTS,301,"Moved",headers,io.BytesIO(b"redirect"))])
        with TemporaryDirectory() as root:
            result=run_probe(Path(root),opener=fake,sleep=lambda delay: None)
            self.assertEqual(fake.urls,[ROBOTS])
            self.assertEqual(result["result"],"stopped_unverified_robots")
