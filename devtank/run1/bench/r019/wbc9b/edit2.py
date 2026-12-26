def sub(p, a, b):
    s = open(p).read(); assert s.count(a) == 1, (p, a); open(p, "w").write(s.replace(a, b))
C = "master/aurora_slice/core.py"
sub(C, '''            back = self._read_back(job)          # read before the job leaves "running", so it can be held
''', '''            try:                                 # read before the job leaves "running", so it can be held
                back = self._read_back(job)
            except OSError:
                adapter.call(agent, "read_group", job.desktop, {"channel": self.channel})   # away: raises
                try:
                    back = self._read_back(job)
                except OSError:
                    back = []        # Buzz answers, the checker still cannot read: a failed check (E0073)
''')
T = "master/tests/test_outage.py"
sub(T, '''@pytest.mark.parametrize("lose", ["reply to the post", "read back"])''', '''@pytest.mark.parametrize("lose", ["reply to the post", "everything after the post"])''')
sub(T, '''            hit = "query" not in req if lose == "reply to the post" else "query" in req and s.buzz_mock.log
            out = transport(req)
            if armed and hit:
                armed.clear()
                raise ConnectionError("lost")''', '''            if armed and s.buzz_mock.log and lose != "reply to the post":
                raise ConnectionError("away")
            out = transport(req)
            if armed and "query" not in req and lose == "reply to the post":
                armed.clear()
                raise ConnectionError("lost")''')
sub(T, '''    s = core.Slice(core.load_story(), str(tmp_path))      # what''', '''    armed.clear()
    s = core.Slice(core.load_story(), str(tmp_path))      # what''')
sub(T, '''class Kill(BaseException):''', '''def test_one_lost_read_back_is_read_again_and_the_job_is_done(tmp_path):
    s, me = held_send(tmp_path)
    real, armed = s._read_back, [True]
    def once(job):
        if armed:
            armed.clear()
            raise ConnectionError("lost")
        return real(job)
    s._read_back = once
    s.say("approve the send", me)
    done_once(s)

class Kill(BaseException):''')
P = "master/deploy/staging/outage_check.py"
sub(P, '''"""which: 'reply' loses the answer to the post, 'read' loses the read that follows it."""''', '''"""which: 'reply' loses the answer to the post; 'gone' cuts every call after the post."""''')
sub(P, '''        out = real(path, payload, who)                 # the relay really takes it''', '''        if which == "gone" and armed and posted:
            raise ConnectionError("injected: Buzz is gone")
        out = real(path, payload, who)                 # the relay really takes it''')
sub(P, '''        if armed and posted and path == ("/events" if which == "reply" else "/query"):''', '''        if which == "reply" and armed and posted and path == "/events":''')
sub(P, '''        said = "ConnectionError"
''', '''        said = "ConnectionError"
    armed.clear()
''')
sub(P, '''for w in ("reply", "read"):''', '''for w in ("reply", "gone"):''')
sub(P, "lost %s after the post", "%s after the post")
sub("master/tools/make_designs.py", "test_outage.py::test_a_lost_reply_never_posts_twice", "test_outage.py::test_a_lost_reply_never_posts_twice")  if False else None
