# E0120's three font tests tested web.py's fonts, replaced by brand.py (E0123). One test keeps what they guarded.
import re
p = "master/tests/test_web.py"; s = open(p).read()
a, b = s.index("def test_the_served_page_names_no_outside_font_host"), s.index("def test_the_page_may_reach_this_stack_only")
new = '''def test_the_sign_in_page_faces_are_local_and_inter_is_500_and_600_only():
    html = server.page(MOCKUP)
    assert b"fonts.gstatic.com" not in html and not re.search(rb"<link[^>]+https?://", html)
    css = brand.font("/fonts/fonts.css")[0].decode()
    names = re.findall(r"url\\('/fonts/([^']+)'\\)", css)
    assert names and all(brand.font("/fonts/" + n) for n in names)
    assert set(re.findall(r"'Inter';font-style:normal;font-weight:(\\d+)", css)) == {"500", "600"}
    for bad in ("/fonts/../web.py", "/fonts/OFL-inter.txt", "/fonts/", "/web.py"):
        assert brand.font(bad) is None and web.artwork(bad) is None

'''
s = s[:a] + new + s[b:]
s = s.replace("from aurora_slice import server, web", "from aurora_slice import brand, server, web")
s = s.replace('not in web.SIGNIN and b"/fonts/fonts.css"', 'not in web.SIGNIN and b"/fonts/fonts.css"')
open(p, "w").write(s)
# the live door check named E0120's font file and web.OUTSIDE; the merged stack serves E0123's faces
p = "master/deploy/staging/web_check.py"; s = open(p).read()
for old, new in (('"/fonts/inter-latin-600-normal.woff2"', '"/fonts/inter-latin.woff2"'),
                 ("need(not any(x in page for x in web.OUTSIDE)", 'need(not any(x in page for x in (b"fonts.gstatic.com", b"<link href=\\"https:"))')):
    assert s.count(old) == 1, old; s = s.replace(old, new)
open(p, "w").write(s)
