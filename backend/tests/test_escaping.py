from app.core.escaping import escape_html_meta, strip_javascript_uris


def test_escape_html_meta_and_strip_javascript_uris():
    assert escape_html_meta('<script>alert("x")</script>') == "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"
    assert strip_javascript_uris("javascript:alert(1)") == ""
    assert strip_javascript_uris("DATA:text/html,<script>") == ""
    assert strip_javascript_uris("https://who.int/news") == "https://who.int/news"
