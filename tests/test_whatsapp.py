"""Run with: python3 tests/test_whatsapp.py  (all chats here are made up)"""
import os, sqlite3, subprocess, sys, tempfile, unittest
from datetime import datetime
from pathlib import Path

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "whatsapp", "whatsapp.py")
SCHEMA = """
create table ZWACHATSESSION (Z_PK integer primary key, ZCONTACTJID, ZPARTNERNAME, ZLASTMESSAGEDATE, ZREMOVED integer);
create table ZWAGROUPMEMBER (Z_PK integer primary key, ZCHATSESSION, ZMEMBERJID, ZCONTACTNAME, ZFIRSTNAME);
create table ZWAMEDIAITEM (Z_PK integer primary key, ZTITLE, ZVCARDNAME);
create table ZWAMESSAGE (Z_PK integer primary key, ZCHATSESSION, ZGROUPMEMBER, ZMEDIAITEM, ZISFROMME, ZMESSAGEDATE, ZTEXT, ZMESSAGETYPE);
create table ZWAPROFILEPUSHNAME (Z_PK integer primary key, ZJID, ZPUSHNAME);
"""


def at(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M").timestamp() - 978307200


def build(folder, chats=True):
    """A made-up WhatsApp folder with the real app's table layout."""
    path = os.path.join(folder, "ChatStorage.sqlite")
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=wal")
    db.executescript(SCHEMA)
    if chats:
        db.executemany("insert into ZWACHATSESSION values (?,?,?,?,?)", [
            (1, "1@g.us", "Book Club 📚", at("2026-05-02 09:10"), 0),
            (2, "2@g.us", "Book club snacks", at("2026-04-01 09:00"), 0),
            (3, "3@s.whatsapp.net", "Mia Example", at("2026-05-01 12:01"), 0),
            (4, "4@s.whatsapp.net", "Jérémiah Sample", at("2026-05-01 13:00"), 0),
            (5, "5@g.us", "Book club (left)", at("2026-05-03 09:00"), 1),
            (6, "6@newsletter", "Book club news", at("2026-05-03 09:00"), 0)])
        db.executemany("insert into ZWAGROUPMEMBER values (?,1,?,'','+GIfiwtUGIAE=')",
                       [(1, "a@lid"), (2, "b@lid"), (3, "99991234@lid")])
        db.execute("insert into ZWAPROFILEPUSHNAME values (1, 'b@lid', 'Ben')")
        db.execute("insert into ZWAPROFILEPUSHNAME values (2, 'a@lid', 'ally')")
        db.executemany("insert into ZWAMEDIAITEM values (?,?,null)",
                       [(1, "plan.pdf"), (2, "uyxnPn7ZcxVeYKDeiwZjtwiQ3NPDvvsrldq1MgipAp8="), (3, "the shortlist")])
        db.executemany("insert into ZWAMESSAGE values (?,?,?,?,?,?,?,?)", [
            (1, 1, 1, None, 0, at("2026-05-01 20:00"), "first line\nsecond line", 0),
            (2, 1, None, None, 0, at("2026-05-01 20:01"), "Ben joined", 10),
            (3, 1, 2, 1, 0, at("2026-05-02 09:00"), None, 8),
            (4, 1, 3, 2, 0, at("2026-05-02 09:01"), None, 1),
            (5, 1, 1, 3, 0, at("2026-05-02 09:02"), None, 1),
            (6, 1, 2, None, 0, at("2026-05-02 09:03"), "3B167BA4DCC61AB7064C", 14),
            (7, 1, None, None, 1, at("2026-05-02 09:10"), "Thursday works", 0),
            (8, 3, None, None, 0, at("2026-05-01 12:00"), "Lunch on Tuesday at 12?", 0),
            (9, 3, None, None, 1, at("2026-05-01 12:01"), "Yes!", 0),
            (10, 4, None, None, 0, at("2026-05-01 13:00"), "secret of another chat", 0)])
    db.commit()
    db.close()
    contacts = sqlite3.connect(os.path.join(folder, "ContactsV2.sqlite"))
    contacts.execute("create table ZWAADDRESSBOOKCONTACT (ZLID, ZWHATSAPPID, ZFULLNAME)")
    contacts.execute("insert into ZWAADDRESSBOOKCONTACT values ('a@lid', '358@s.whatsapp.net', 'Alice Saved')")
    contacts.commit()
    contacts.close()
    return path


class Reader(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = build(self.tmp.name)

    def run_it(self, *args, db=None):
        r = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "WHATSAPP_DB": db or self.db, "PYTHONIOENCODING": "utf-8"})
        self.assertNotIn("Traceback", r.stderr)
        return r.returncode, r.stdout, r.stderr

    def test_group_chat(self):
        code, out, _ = self.run_it("read", "book club 📚")
        self.assertEqual(code, 0)
        self.assertEqual(out.split("\n\n", 1)[1], """Fri 2026-05-01
20:00 Alice Saved: first line
      second line

Sat 2026-05-02
09:00 Ben: [document] plan.pdf
09:01 unknown member …1234: [image]
09:02 Alice Saved: [image] the shortlist
09:03 Ben: [deleted or reaction]
09:10 Me: Thursday works
""")

    def test_reads_only_the_named_chat(self):
        code, out, _ = self.run_it("read", "Mia Example")
        self.assertEqual(code, 0)
        self.assertIn("12:00 Mia Example: Lunch on Tuesday at 12?", out)
        self.assertNotIn("secret", out)

    def test_whole_words_come_before_parts_of_words(self):
        self.assertIn("Mia Example", self.run_it("find", "mia")[1])
        self.assertNotIn("Sample", self.run_it("find", "mia")[1])
        self.assertIn("Jérémiah", self.run_it("find", "jeremi")[1])

    def test_several_matches_are_listed_not_read(self):
        code, out, _ = self.run_it("read", "club")
        self.assertEqual(code, 2)
        self.assertEqual(out.count("\n"), 2)  # the chat you left and the newsletter aren't offered
        self.assertNotIn("Thursday", out)

    def test_no_match_and_bad_requests(self):
        self.assertEqual(self.run_it("read", "nobody")[0], 2)
        self.assertEqual(self.run_it("read", "a")[0], 1)
        self.assertEqual(self.run_it("read", "mia", "--last", "900")[0], 1)

    def test_last_and_since(self):
        _, out, _ = self.run_it("read", "book club 📚", "--last", "1", "--since", "2026-05-02")
        self.assertIn("There may be more", out)
        self.assertIn("Thursday works", out)
        self.assertNotIn("plan.pdf", out)

    def test_database_is_not_changed(self):
        before = Path(self.db).read_bytes()
        self.run_it("read", "mia")
        self.assertEqual(before, Path(self.db).read_bytes())

    def test_setup_ready(self):
        code, out, _ = self.run_it("setup")
        self.assertEqual((code, out.split("\n")[:2]), (0, ["READY", "Newest message on this Mac: 2026-05-02 09:10"]))

    def test_setup_without_whatsapp(self):
        code, out, _ = self.run_it("setup", db="/nonexistent/ChatStorage.sqlite")
        self.assertEqual(code, 3)
        self.assertIn("whatsapp_missing", out)

    @unittest.skipIf(os.geteuid() == 0, "root can read everything")
    def test_setup_without_permission(self):
        os.chmod(self.db, 0)
        for args in (["setup"], ["read", "mia"]):
            code, out, _ = self.run_it(*args)
            self.assertEqual(code, 3)
            self.assertIn("permission_needed", out)

    def test_setup_before_chats_arrive(self):
        with tempfile.TemporaryDirectory() as empty:
            code, out, _ = self.run_it("setup", db=build(empty, chats=False))
        self.assertEqual(code, 3)
        self.assertIn("no_chats", out)

    def test_setup_after_a_layout_change(self):
        db = sqlite3.connect(self.db)
        db.execute("alter table ZWAMESSAGE rename column ZTEXT to ZBODY")
        db.commit()
        db.close()
        code, out, _ = self.run_it("read", "mia")
        self.assertEqual(code, 3)
        self.assertIn("layout_changed", out)


if __name__ == "__main__":
    unittest.main()
