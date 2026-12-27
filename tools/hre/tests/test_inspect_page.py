from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from hre.inspect_page import inspect_page


class InspectTests(unittest.TestCase):
    def probe(self, text, url="https://example.invalid/topic/"):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "page.html"
            p.write_text(text, encoding="utf-8")
            return inspect_page(p, url)

    def test_invision_structural_signals_and_excludes_fake_script(self):
        r = self.probe("""<html><title>Fixture</title><script>let t='<article class="ipsComment">'</script>
        <article class="cPost ipsComment" id="elComment_123"><div data-role="commentContent">
        This is deliberate synthetic placeholder prose. <blockquote data-ipsquote>Old quote</blockquote>
        <time datetime="2020-06-12">June 12</time><a href="#elComment_123">link</a></div></article>""")
        self.assertEqual(r["status"], "invision_candidate")
        self.assertEqual(r["signals"]["invision_post_candidate"], 1)
        self.assertEqual(r["signals"]["invision_quote_candidate"], 1)
        self.assertEqual(r["signals"]["invision_permalink_links"], 1)
        self.assertEqual(r["automatic_access_permission"], "not_assessed")

    def test_discuz_candidate(self):
        r = self.probe('<html><title>Fixture</title><div id="post_42"><td id="postmessage_42" class="t_f">测试样本。This text is long enough for the probe.</td></div>')
        self.assertEqual(r["status"], "discuz_candidate")
        self.assertEqual(r["signals"]["discuz_post_or_body"], 2)

    def test_capture_is_not_publication(self):
        r = self.probe('<html><title>Fixture</title><main>This is a fake product for checking an archived URL.</main>',
                       "https://web.archive.org/web/20130520172917/http://example.invalid/product?info=3765")
        self.assertEqual(r["archive"]["capture_stamp_from_url"], "20130520172917")
        self.assertEqual(r["archive"]["original_url_from_replay"], "http://example.invalid/product?info=3765")
        self.assertIsNone(r["archive"]["content_publication_date"])

    def test_gate_does_not_pass(self):
        r = self.probe('<html><title>Just a moment...</title><article class="ipsComment" id="elComment_1"><div data-role="commentContent">This is a synthetic security interstitial page, not an article.</div>')
        self.assertEqual(r["status"], "possible_gate_or_empty")

    def test_invision_post_adapter_date_precedence_and_quote_isolation(self):
        from hre.invision import extract_posts
        sample = """<article id="elComment_44" class="ipsComment">
        <aside><h3 class="cAuthorPane_author">用户甲</h3><time datetime="2004-01-01">joined</time></aside>
        <div id="comment-44_wrap"><time datetime="2011-03-16">date</time>
        <a href="#findComment-44">permalink</a><div data-role="commentContent">
        <blockquote data-ipsquote data-ipsquote-username="用户乙"><time datetime="2003-02-01">date</time>被引句</blockquote>
        <p>作者正文</p></div></div></article>"""
        row, = extract_posts(sample.encode(), "https://forum.invalid/sample")
        self.assertEqual(row["datetime_raw"], "2011-03-16")
        self.assertEqual(row["author"], "用户甲")
        self.assertEqual(row["text"], "作者正文")
        self.assertEqual(row["quotes"][0]["author_hint"], "用户乙")
        self.assertEqual(row["permalink"], "https://forum.invalid/sample#findComment-44")

    def test_product_and_archive_content_scope(self):
        r = self.probe("""<html><title>Fixture product</title>
        <div id="shopify-section-static-product"><h1 class="product-title">Fake product</h1>
        <table class="spec-table"><tr><td>Long synthetic specifications placeholder</td></tr></table></div>
        <aside><h1>Promotional heading</h1><table class="spec-table"></table></aside></html>""")
        self.assertEqual(r["content_scope"], {"scope":"shopify-section-static-product",
                         "heading_count":1,"spec_table_count":1})
        r = self.probe("""<html><title>Archive fixture</title><div id="wm-ipp"><h1>Toolbar</h1></div>
        <div id="content"><h1>Fake original title</h1><h1>Fake original title</h1></div>""",
                       "https://web.archive.org/web/20130520172917/http://example.invalid/product?info=3765")
        self.assertEqual(r["content_scope"]["distinct_headings"], 1)
        self.assertEqual(r["content_scope"]["heading_count"], 2)
        self.assertEqual(r["signals"]["wayback_toolbar"], 1)
