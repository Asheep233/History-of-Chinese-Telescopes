from email.message import Message
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from hre.astronomy_probe import FEEDS, robots_rule, run_feeds


class Reply(io.BytesIO):
    def __init__(self, body, mime):
        super().__init__(body)
        self.status=200
        self.headers=Message()
        self.headers["Content-Type"]=mime


class Wire:
    def __init__(self):
        self.calls=[]
        self.responses=iter([
            Reply(b"User-agent: *\nDisallow: /private/*\nCrawl-delay: 3\n", "text/plain"),
            Reply(b'{"Next":"https://fixture.invalid/second","Collections":[{"ID":"1","ReferenceURL":"https://fixture.invalid/image"}]}',"application/json"),
            Reply(b"User-agent: *\nDisallow: /images/*\n","text/plain")])

    def open(self, request, timeout):
        self.calls.append(request.full_url)
        return next(self.responses)


class AstronomyTests(unittest.TestCase):
    def test_serial_no_next_or_media_robot_block(self):
        wire=Wire()
        waits=[]
        with TemporaryDirectory() as tmp:
            report=run_feeds(Path(tmp),opener=wire,sleep=waits.append)
            self.assertEqual(wire.calls,["https://www.eso.org/robots.txt",FEEDS[0][1],
                                         "https://esahubble.org/robots.txt"])
            self.assertEqual(waits,[3,2])
            self.assertEqual(report["sites"][0]["feed_rows"],1)
            self.assertEqual(report["sites"][1]["outcome"],"stopped_at_policy")
            self.assertEqual(len(list((Path(tmp)/"blobs").glob("*/*"))),1)

    def test_most_specific_rule(self):
        raw=b"User-agent: *\nDisallow: /public/*\nAllow: /public/images/d2d/$\n"
        self.assertTrue(robots_rule(raw,FEEDS[0][1])[0])
        self.assertFalse(robots_rule(raw,FEEDS[0][1]+"other")[0])

    def test_forum_probe_never_persists_body(self):
        from hre.astronomy_probe import run_forum_sample
        wire=Wire()
        wire.responses=iter([
            Reply(b"User-agent: *\nDisallow: /private/\n","text/plain"),
            Reply(b'<html><title>Public fixture</title><article id="elComment_12"><header><time datetime="2010-01-01">stamp</time></header><div data-role="commentContent">fake personal string</div></article></html>',"text/html")])
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            report=run_forum_sample(root,opener=wire,sleep=lambda n: None)
            self.assertEqual(report["outcome"],"parsed")
            self.assertEqual(report["posts"],1)
            self.assertEqual(list(root.iterdir()),[root/"forum-report.json"])
            self.assertNotIn("fake personal string",(root/"forum-report.json").read_text())

    def test_forum_robot_fails_before_topic(self):
        from hre.astronomy_probe import run_forum_sample
        wire=Wire()
        wire.responses=iter([Reply(b"User-agent: *\nDisallow: /forums/\n","text/plain")])
        with TemporaryDirectory() as tmp:
            report=run_forum_sample(Path(tmp),opener=wire,sleep=lambda n: None)
            self.assertEqual(report["outcome"],"stopped_at_policy")
            self.assertEqual(len(wire.calls),1)
