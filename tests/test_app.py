"""Automated test cases. Run from the project folder:  python -m unittest discover -s tests -v"""
import os, re, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "ai_module"))
from app import create_app          # noqa: E402
import engine                       # noqa: E402
from logic import can_login, should_escalate   # noqa: E402
from number_systems import convert_decimal, ipv4_to_binary   # noqa: E402


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False); self.tmp.close()
        os.remove(self.tmp.name)                      # let the app create & seed a fresh DB
        self.app = create_app(self.tmp.name); self.c = self.app.test_client()

    def tearDown(self):
        if os.path.exists(self.tmp.name): os.remove(self.tmp.name)

    def token(self, path="/login"):
        html = self.c.get(path).get_data(as_text=True)
        return re.search(r'name="csrf_token" value="([0-9a-f]+)"', html).group(1)

    def login(self, email="demo@example.com", pw="Demo@1234"):
        return self.c.post("/login", data={"email": email, "password": pw, "csrf_token": self.token()}, follow_redirects=True)

    # TC-01
    def test_01_register_valid(self):
        r = self.c.post("/register", data={"name": "New User", "email": "new@example.com", "password": "Passw0rdX",
                                           "csrf_token": self.token("/register")}, follow_redirects=True)
        self.assertIn("Account created", r.get_data(as_text=True))
    # TC-02
    def test_02_login_wrong_password(self):
        self.assertIn("Invalid credentials", self.login(pw="wrong").get_data(as_text=True))
    # TC-03
    def test_03_login_valid(self):
        self.assertIn("Dashboard", self.login().get_data(as_text=True))
    # TC-04
    def test_04_register_weak_password(self):
        r = self.c.post("/register", data={"name": "Bob", "email": "b@example.com", "password": "short",
                                           "csrf_token": self.token("/register")}, follow_redirects=True)
        self.assertIn("Password needs", r.get_data(as_text=True))
    # TC-05
    def test_05_ai_valid_query(self):
        self.login(); t = self.token("/report")
        r = self.c.post("/api/diagnose", json={"description": "wifi not working cannot connect"}, headers={"X-CSRF-Token": t})
        self.assertEqual(r.status_code, 200); self.assertEqual(r.get_json()["matches"][0]["id"], "no_wifi")
    # TC-06
    def test_06_ai_empty_input(self):
        self.login(); t = self.token("/report")
        r = self.c.post("/api/diagnose", json={"description": ""}, headers={"X-CSRF-Token": t})
        self.assertEqual(r.status_code, 400)
    # TC-07
    def test_07_create_and_read_ticket(self):
        self.login(); t = self.token("/report")
        r = self.c.post("/tickets/create", data={"title": "Laptop hot", "description": "laptop is too hot and fan is loud",
                        "csrf_token": t}, follow_redirects=True)
        self.assertIn("Laptop hot", r.get_data(as_text=True)); self.assertIn("CPU / Cooling", r.get_data(as_text=True))
    # TC-08
    def test_08_search_filter(self):
        self.login(); r = self.c.get("/tickets?q=Printer").get_data(as_text=True)
        self.assertIn("Printer offline", r); self.assertNotIn("Disk almost full", r)
    # TC-09
    def test_09_update_ticket(self):
        self.login(); t = self.token("/tickets")
        self.c.post("/tickets/9/update", data={"status": "Resolved", "description": "fixed now thanks", "csrf_token": t})
        self.assertIn("Resolved", self.c.get("/tickets/9").get_data(as_text=True))
    # TC-10
    def test_10_delete_ticket(self):
        self.login(); t = self.token("/tickets")
        self.c.post("/tickets/9/delete", data={"csrf_token": t})
        self.assertEqual(self.c.get("/tickets/9").status_code, 404)
    # TC-11
    def test_11_access_control_other_users_ticket(self):
        self.login(); self.assertEqual(self.c.get("/tickets/1").status_code, 404)   # ticket 1 belongs to Ali
    # TC-12
    def test_12_csrf_blocks_forged_post(self):
        self.login(); r = self.c.post("/tickets/9/delete", data={})
        self.assertEqual(r.status_code, 400)
    # TC-13
    def test_13_protected_page_requires_login(self):
        self.assertEqual(self.c.get("/tickets").status_code, 302)
    # TC-14
    def test_14_sql_injection_is_harmless(self):
        self.login(); r = self.c.get("/tickets?q=' OR '1'='1")
        self.assertEqual(r.status_code, 200); self.assertNotIn("Printer offline", r.get_data(as_text=True))
    # TC-15
    def test_15_invalid_ip_tool(self):
        self.login(); t = self.token("/tools")
        r = self.c.post("/tools", data={"kind": "ip", "value": "999.1.1.1", "csrf_token": t})
        self.assertIn("valid IPv4", r.get_data(as_text=True))


class UnitTests(unittest.TestCase):
    def test_boolean_login_truth_table(self):
        self.assertTrue(can_login(1, 1, 1))
        for combo in [(0,0,0),(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1),(1,1,0)]:
            self.assertFalse(can_login(*combo))
    def test_boolean_escalation(self):
        self.assertTrue(should_escalate(1, 0, 0)); self.assertTrue(should_escalate(0, 1, 0))
        self.assertFalse(should_escalate(1, 1, 1)); self.assertFalse(should_escalate(0, 0, 0))
    def test_number_conversion(self):
        r = convert_decimal(255); self.assertEqual((r["binary"], r["octal"], r["hex"]), ("11111111", "377", "FF"))
    def test_ip_conversion(self):
        self.assertEqual(ipv4_to_binary("192.168.1.1")["binary"], "11000000.10101000.00000001.00000001")
    def test_ai_no_match(self):
        self.assertEqual(engine.diagnose("zzz qqq xxx"), [])
    def test_ai_five_inputs(self):
        cases = {"laptop is very slow and freezing": "slow_pc", "blue screen stop code": "bsod",
                 "no sound from speakers": "no_sound", "printer offline cannot print": "printer",
                 "browser pop-ups maybe a virus": "malware"}
        for text, expected in cases.items():
            self.assertEqual(engine.diagnose(text)[0]["id"], expected, text)

if __name__ == "__main__":
    unittest.main()
