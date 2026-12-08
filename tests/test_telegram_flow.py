import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import panel


class TelegramFlowTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        data = Path(self.temp_dir.name)
        password_file = data / "admin_password"
        password_file.write_text("test-admin-password-123", encoding="utf-8")
        panel.DATA = data
        panel.DB_PATH = data / "panel.db"
        panel.ADMIN_PASSWORD_FILE = password_file
        panel.initialize_database()
        self.owner = panel.admin_record(panel.ADMIN_USERNAME)
        self.replies = []
        self.original_reply = panel.telegram_reply
        self.original_api = panel.telegram_api
        panel.telegram_reply = self._capture_reply
        panel.telegram_api = lambda *_args, **_kwargs: True

    def tearDown(self):
        panel.telegram_reply = self.original_reply
        panel.telegram_api = self.original_api
        self.temp_dir.cleanup()

    def _capture_reply(self, _token, chat_id, text, **kwargs):
        self.replies.append((chat_id, text, kwargs))

    @staticmethod
    def _message(text):
        return {
            "message": {
                "chat": {"id": 123456789, "type": "private"},
                "from": {"id": 123456789, "first_name": "Test", "username": "tester"},
                "text": text,
            }
        }

    @staticmethod
    def _callback(data):
        return {
            "callback_query": {
                "id": "callback-1",
                "data": data,
                "from": {"id": 123456789, "first_name": "Test", "username": "tester"},
                "message": {"chat": {"id": 123456789, "type": "private"}},
            }
        }

    def test_menu_is_simple_and_contains_no_reseller_actions(self):
        menu = json.loads(panel.telegram_menu())
        labels = [button["text"] for row in menu["inline_keyboard"] for button in row]
        self.assertEqual(labels, [
            "🎁 دریافت تست رایگان",
            "🛒 خرید VPN",
            "📊 حجم باقی‌مانده سرویس",
            "☎️ ارتباط با ما",
            "📖 راهنما و نرم‌افزارهای اتصال",
        ])
        self.assertNotIn("نماینده", " ".join(labels))

    def test_new_customer_must_register_before_seeing_menu(self):
        panel.handle_telegram_update(self.owner, "token", self._message("/start"))
        customer = panel.telegram_customer(panel.ADMIN_USERNAME, "123456789")
        self.assertEqual(customer["registered_at"], "")
        markup = json.loads(self.replies[-1][2]["reply_markup"])
        self.assertEqual(markup["inline_keyboard"][0][0]["callback_data"], "register")

        panel.handle_telegram_update(self.owner, "token", self._callback("register"))
        customer = panel.telegram_customer(panel.ADMIN_USERNAME, "123456789")
        self.assertTrue(customer["registered_at"])
        self.assertTrue(self.replies[-1][2]["menu"])

    def test_help_contains_platform_apps(self):
        help_text = panel.telegram_help_text()
        self.assertIn("Android — NPV Tunnel", help_text)
        self.assertIn("iPhone / iPad — NPV Tunnel", help_text)
        self.assertIn("Windows — NetMod", help_text)
        self.assertIn("Windows — Nekoray", help_text)

    def test_html_shell_uses_spanish_ltr_and_translates_navigation_copy(self):
        rendered = panel.page("داشبورد", "<p>حساب‌های مشتریان</p>")
        self.assertIn('<html lang="es" dir="ltr">', rendered)
        self.assertIn("Panel principal", rendered)
        self.assertIn("Cuentas de clientes", rendered)
        self.assertNotIn('dir="rtl"', rendered)
        self.assertNotIn("حساب‌های مشتریان", rendered)

    def test_dashboard_empty_state_is_rendered_in_spanish(self):
        panel.sample_accounting = lambda: None
        panel.user_processes = lambda: {}
        rendered = panel.dashboard({"u": "admin", "csrf": "test", "role": "owner"})
        self.assertIn("Bienvenido al panel de gestión SSH", rendered)
        self.assertIn("Todavía no hay cuentas de clientes.", rendered)
        self.assertNotRegex(rendered, r"[\u0600-\u06ff]")

    def test_reseller_account_visibility_is_isolated_and_observations_are_editable(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.executemany(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,created_at,updated_at)
                VALUES(?,x'01',x'01','reseller','admin',10737418240,'2099-01-01',1,?,?)""",
                [("seller_one", now, now), ("seller_two", now, now)],
            )
            conn.executemany(
                """INSERT INTO users(username,owner_username,note,traffic_limit,
                expires_on,created_at,updated_at) VALUES(?,?,?,?,?,?,?)""",
                [
                    ("ownclient", "seller_one", "Pago anotado por la dueña", 1073741824, "2099-01-01", now, now),
                    ("otherclient", "seller_two", "Privado de otro vendedor", 1073741824, "2099-01-01", now, now),
                ],
            )
        seller = {"u": "seller_one", "csrf": "test", "role": "reseller"}
        self.assertIsNotNone(panel.visible_user(seller, "ownclient"))
        self.assertIsNone(panel.visible_user(seller, "otherclient"))
        form = panel.user_form(seller, panel.visible_user(seller, "ownclient"))
        self.assertIn("Observaciones", form)
        self.assertIn("Pago anotado por la dueña", form)
        self.assertIn('name="note"', form)
        self.assertIn('type="hidden" name="owner_username" value="seller_one"', form)
        dashboard = panel.dashboard(seller, search="Privado de otro vendedor")
        self.assertNotIn("otherclient", dashboard)
        self.assertNotIn("Privado de otro vendedor", dashboard)

    def test_categories_are_owned_scoped_and_cannot_be_deleted_while_in_use(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.executemany(
                "INSERT INTO admins(username,salt,password_hash,role,parent_username,traffic_credit,expires_on,enabled,created_at,updated_at) VALUES(?,x'01',x'01','reseller','admin',1073741824,'2099-01-01',1,?,?)",
                [("category_seller_a", now, now), ("category_seller_b", now, now)],
            )
        owner_session = {"u": panel.ADMIN_USERNAME, "csrf": "owner-csrf", "role": "owner"}
        seller_session = {"u": "category_seller_a", "csrf": "seller-csrf", "role": "reseller"}

        class FakeRequest:
            source_ip = "127.0.0.1"
            def __init__(self, path, session, submitted):
                self.path, self.test_session, self.submitted = path, session, submitted
            def read_form(self): return self.submitted
            def require_session(self): return self.test_session
            def require_csrf(self, _session, submitted): return submitted.get("csrf") == self.test_session["csrf"]
            def send_html(self, content, status=200): self.response = (status, content)
            def redirect(self, location, cookie=None): self.response = (302, location)

        create = FakeRequest("/categories/create", owner_session, {"csrf":"owner-csrf", "owner_username":"category_seller_a", "name":"Premium"})
        panel.Handler.do_POST(create)
        self.assertEqual(create.response[0], 302)
        self.assertIn("owner=category_seller_a", create.response[1])
        self.assertIn("Premium", panel.categories_page(seller_session))
        self.assertNotIn("Premium", panel.categories_page({"u":"category_seller_b", "csrf":"b", "role":"reseller"}))

        now = panel.iso_now()
        panel.insert_panel_user(
            username="categorized_client", traffic_limit=1024, expires_on="2099-01-01", expires_at="",
            max_connections=1, enabled=1, note="", password_hash="mock", credential_token="mock",
            owner_username="category_seller_a", source="panel", created_at=now, category="Premium",
        )
        seller_form = panel.user_form(seller_session, panel.visible_user(seller_session, "categorized_client"))
        self.assertIn('name="category"', seller_form)
        self.assertIn('value="Premium" selected', seller_form)
        with patch.object(panel, "sample_accounting"), patch.object(panel, "user_processes", return_value={}):
            dashboard = panel.dashboard(seller_session, category_filter="Premium")
        self.assertIn("categorized_client", dashboard)
        self.assertIn("Premium", dashboard)
        used_delete = FakeRequest("/categories/delete", owner_session, {"csrf":"owner-csrf", "owner_username":"category_seller_a", "name":"Premium"})
        panel.Handler.do_POST(used_delete)
        self.assertEqual(used_delete.response[0], 400)
        with panel.db() as conn:
            self.assertIsNotNone(conn.execute("SELECT 1 FROM categories WHERE owner_username='category_seller_a' AND name='Premium'").fetchone())
        invalid_create = FakeRequest("/categories/create", seller_session, {"csrf":"seller-csrf", "owner_username":"category_seller_b", "name":"Intrusión"})
        panel.Handler.do_POST(invalid_create)
        self.assertEqual(invalid_create.response[0], 302)
        with panel.db() as conn:
            self.assertIsNone(conn.execute("SELECT 1 FROM categories WHERE owner_username='category_seller_b' AND name='Intrusión'").fetchone())
            self.assertIsNotNone(conn.execute("SELECT 1 FROM categories WHERE owner_username='category_seller_a' AND name='Intrusión'").fetchone())

    def test_account_observations_save_and_render_escaped_in_edit_form(self):
        now = panel.iso_now()
        panel.insert_panel_user(
            username="note_customer", traffic_limit=1024**3, expires_on="2099-01-01",
            expires_at="", max_connections=1, enabled=1, note="Anterior", password_hash="mock",
            credential_token="mock", owner_username=panel.ADMIN_USERNAME, source="panel", created_at=now,
        )
        session = {"u": panel.ADMIN_USERNAME, "csrf": "owner-csrf", "role": "owner"}
        fake = type("FakeRequest", (), {})()
        fake.path = "/users/update"
        fake.source_ip = "127.0.0.1"
        fake.read_form = lambda: {
            "csrf": "owner-csrf", "username": "note_customer", "owner_username": panel.ADMIN_USERNAME,
            "limit_gb": "1", "expires_on": "2099-01-01", "max_connections": "1", "enabled": "1",
            "note": "Llamar <cliente> & confirmar renovación",
        }
        fake.require_session = lambda: session
        fake.require_csrf = lambda _session, form: form.get("csrf") == session["csrf"]
        fake.redirect = lambda location, cookie=None: setattr(fake, "response", (302, location))
        fake.send_html = lambda content, status=200: setattr(fake, "response", (status, content))
        with patch.object(panel, "reconcile_accounts"):
            panel.Handler.do_POST(fake)
        self.assertEqual(fake.response[0], 302)
        with panel.db() as conn:
            row = conn.execute("SELECT note FROM users WHERE username='note_customer'").fetchone()
        self.assertEqual(row["note"], "Llamar <cliente> & confirmar renovación")
        rendered = panel.user_form(session, panel.visible_user(session, "note_customer"))
        self.assertIn("Observaciones", rendered)
        self.assertIn("Llamar &lt;cliente&gt; &amp; confirmar renovación", rendered)
        self.assertNotIn("Llamar <cliente>", rendered)
        self.assertIn("Editar cuenta", rendered)
        self.assertNotRegex(rendered, r"[\u0600-\u06ff]")

    def test_admin_trial_form_has_duration_and_persistent_observations_field(self):
        session = {"u": panel.ADMIN_USERNAME, "csrf": "test-csrf", "role": "owner"}
        rendered = panel.user_form(session, test_mode=True)
        self.assertIn('action="/users/create-test"', rendered)
        self.assertIn('name="test_hours"', rendered)
        for hours in (2, 6, 12, 24):
            self.assertIn(f'value="{hours}"', rendered)
        self.assertIn("Observaciones", rendered)
        self.assertIn('name="note"', rendered)
        self.assertIn("Se calculará automáticamente", rendered)
        self.assertIn('name="max_connections"', rendered)

    def test_admin_trial_record_persists_note_expiry_and_trial_marker(self):
        expiry = panel.trial_expiry(2)
        panel.insert_panel_user(
            username="demo_persistente",
            traffic_limit=1024**3,
            expires_on=panel.dt.datetime.fromisoformat(expiry).date().isoformat(),
            expires_at=expiry,
            max_connections=1,
            enabled=1,
            note="Nota de prueba persistente",
            password_hash="mock-password-hash",
            credential_token="mock-encrypted-credential",
            owner_username=panel.ADMIN_USERNAME,
            source="panel_test",
            created_at=panel.iso_now(),
        )
        with panel.db() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", ("demo_persistente",)).fetchone()
        self.assertEqual(row["source"], "panel_test")
        self.assertEqual(row["note"], "Nota de prueba persistente")
        self.assertEqual(row["max_connections"], 1)
        edit_form = panel.user_form({"u": panel.ADMIN_USERNAME, "csrf": "test", "role": "owner"}, row)
        self.assertIn("La hora exacta de vencimiento se conserva al editar.", edit_form)
        self.assertIn('type="hidden" name="expires_on"', edit_form)
        self.assertEqual(panel.expiry_for_account_update(row, row["expires_on"]), (row["expires_on"], row["expires_at"]))
        remaining = panel.dt.datetime.fromisoformat(row["expires_at"]) - panel.utcnow()
        self.assertGreater(remaining.total_seconds(), 7100)
        self.assertLessEqual(remaining.total_seconds(), 7200)

    def test_admin_trial_submission_persists_without_touching_system_accounts(self):
        token = panel.sign_session(panel.ADMIN_USERNAME)
        session = panel.verify_session(token)
        form = {
            "csrf": session["csrf"],
            "username": "handler_demo_trial",
            "password": "temporary-test-password",
            "limit_gb": "1",
            "test_hours": "6",
            "max_connections": "2",
            "enabled": "1",
            "note": "Creada por prueba aislada del manejador",
        }

        class FakeRequest:
            path = "/users/create-test"
            source_ip = "127.0.0.1"
            is_https = False

            def read_form(self):
                return form

            def require_session(self):
                return session

            def require_csrf(self, _session, submitted):
                return submitted.get("csrf") == session["csrf"]

            def send_html(self, content, status=200):
                self.response = (status, content)

        request = FakeRequest()
        with (
            patch.object(panel, "create_unix_user", return_value="mock-password-hash") as create_user,
            patch.object(panel, "reconcile_accounts"),
        ):
            panel.Handler.do_POST(request)
            create_user.assert_called_once_with("handler_demo_trial", "temporary-test-password")
        self.assertEqual(request.response[0], 200)
        self.assertIn("Prueba creada", request.response[1])
        with panel.db() as conn:
            row = conn.execute("SELECT * FROM users WHERE username=?", ("handler_demo_trial",)).fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row["source"], "panel_test")
        self.assertEqual(row["note"], "Creada por prueba aislada del manejador")
        self.assertEqual(row["max_connections"], 2)
        remaining = panel.dt.datetime.fromisoformat(row["expires_at"]) - panel.utcnow()
        self.assertGreater(remaining.total_seconds(), 5 * 3600 + 59 * 60)
        self.assertLessEqual(remaining.total_seconds(), 6 * 3600)

    def test_trial_expiry_uses_selected_hours_and_rejects_other_values(self):
        start = panel.dt.datetime(2026, 12, 7, 22, 0, tzinfo=panel.dt.timezone.utc)
        self.assertEqual(panel.trial_expiry(2, start), "2026-12-08T00:00:00+00:00")
        self.assertEqual(panel.trial_expiry(24, start), "2026-12-08T22:00:00+00:00")
        with self.assertRaisesRegex(ValueError, "2, 6, 12 o 24"):
            panel.trial_expiry(3, start)

    def test_only_owner_can_create_and_manage_reseller_panels(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,can_create_resellers,created_at,updated_at)
                VALUES('seller_gate',x'01',x'01','reseller','admin',10737418240,'2099-01-01',1,1,?,?)""",
                (now, now),
            )
        panel.initialize_database()
        seller_session = {"u": "seller_gate", "role": "reseller", "csrf": "seller-csrf"}
        owner_session = {"u": panel.ADMIN_USERNAME, "role": "owner", "csrf": "owner-csrf"}
        self.assertTrue(panel.can_create_resellers(owner_session))
        self.assertFalse(panel.can_create_resellers(seller_session))
        self.assertFalse(panel.can_manage_reseller(seller_session, "seller_gate"))
        owner_reseller_page = panel.resellers_page(owner_session)
        seller_reseller_page = panel.resellers_page(seller_session)
        self.assertIn("Abrir panel", owner_reseller_page)
        self.assertIn("No tienes permiso", seller_reseller_page)
        self.assertNotIn("href=\"/resellers/edit?u=seller_gate\"", seller_reseller_page)
        self.assertNotIn("name=\"can_create_resellers\"", panel.reseller_form(owner_session))

        form = {
            "csrf": seller_session["csrf"], "username": "seller_intrusion", "password": "seller-password",
            "credit_gb": "1", "expires_on": "2099-01-01", "parent_username": "seller_gate",
            "enabled": "1", "note": "", "contact_text": "", "public_sales_enabled": "0",
            "public_name": "", "can_create_resellers": "1", "notification_telegram_id": "",
        }

        class FakeRequest:
            path = "/resellers/create"
            source_ip = "127.0.0.1"
            def __init__(self, session, submitted): self.test_session, self.submitted = session, submitted
            def read_form(self): return self.submitted
            def require_session(self): return self.test_session
            def require_csrf(self, _session, submitted): return submitted.get("csrf") == self.test_session["csrf"]
            def send_html(self, content, status=200): self.response = (status, content)
            def redirect(self, location, cookie=None): self.response = (302, location)

        request = FakeRequest(seller_session, form)
        panel.Handler.do_POST(request)
        self.assertEqual(request.response[0], 400)
        with panel.db() as conn:
            self.assertIsNone(conn.execute("SELECT 1 FROM admins WHERE username='seller_intrusion'").fetchone())
            self.assertEqual(conn.execute("SELECT can_create_resellers FROM admins WHERE username='seller_gate'").fetchone()[0], 0)

        admin_form = dict(form, csrf=owner_session["csrf"], username="owner_created_seller", parent_username="seller_gate")
        owner_request = FakeRequest(owner_session, admin_form)
        panel.Handler.do_POST(owner_request)
        self.assertEqual(owner_request.response[0], 302)
        with panel.db() as conn:
            created = conn.execute("SELECT role,parent_username,can_create_resellers FROM admins WHERE username='owner_created_seller'").fetchone()
        self.assertEqual(tuple(created), ("reseller", panel.ADMIN_USERNAME, 0))
        self.assertTrue(panel.can_manage_reseller(owner_session, "owner_created_seller"))
        panel.insert_panel_user(
            username="seller_owned_account", traffic_limit=1024, expires_on="2099-01-01",
            expires_at="", max_connections=1, enabled=1, note="", password_hash="mock",
            credential_token="mock", owner_username="owner_created_seller", source="panel",
            created_at=panel.iso_now(),
        )
        panel.insert_panel_user(
            username="other_seller_account", traffic_limit=1024, expires_on="2099-01-01",
            expires_at="", max_connections=1, enabled=1, note="", password_hash="mock",
            credential_token="mock", owner_username="seller_gate", source="panel",
            created_at=panel.iso_now(),
        )
        with panel.db() as conn:
            conn.execute(
                "INSERT INTO audit_log(created_at,actor,action,target,detail,source_ip) VALUES(?,?,?,?,?,?)",
                (panel.iso_now(), "owner_created_seller", "user.extend", "seller_owned_account", "days=30", "127.0.0.1"),
            )
        reseller_page = panel.resellers_page(owner_session)
        self.assertIn("Cuentas: 1 · Vigentes: 1", reseller_page)
        self.assertIn("Tráfico registrado: 0.0 B", reseller_page)
        self.assertIn("Última acción: user.extend · seller_owned_account", reseller_page)
        self.assertIsNotNone(panel.visible_user(owner_session, "seller_owned_account"))
        seller_panel_session = {"u": "owner_created_seller", "role": "reseller", "csrf": "seller-panel"}
        self.assertIsNotNone(panel.visible_user(seller_panel_session, "seller_owned_account"))
        self.assertIn("Abrir panel", panel.resellers_page(owner_session))
        owner_dashboard = panel.dashboard(owner_session, group="owner_created_seller")
        self.assertIn("seller_owned_account", owner_dashboard)
        self.assertNotIn("other_seller_account", owner_dashboard)
        self.assertIn('/users/new?owner=owner_created_seller', owner_dashboard)
        self.assertIn('/users/new?test=1&owner=owner_created_seller', owner_dashboard)
        self.assertIn("Dar de baja", owner_reseller_page)
        owner_new_account = panel.user_form(owner_session, default_owner="owner_created_seller")
        self.assertIn('value="owner_created_seller" selected', owner_new_account)
        self.assertIn('value="admin"', owner_new_account)

    def test_owner_can_suspend_and_reactivate_reseller_panel(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,created_at,updated_at)
                VALUES('seller_suspend',x'01',x'01','reseller','admin',10737418240,'2099-01-01',1,?,?)""",
                (now, now),
            )
        panel.insert_panel_user(
            username="suspend_target", traffic_limit=1024, expires_on="2099-01-01", expires_at="",
            max_connections=1, enabled=1, note="", password_hash="mock", credential_token="mock",
            owner_username="seller_suspend", source="panel", created_at=now,
        )
        session = {"u": panel.ADMIN_USERNAME, "role": "owner", "csrf": "owner-csrf"}

        class FakeRequest:
            source_ip = "127.0.0.1"
            path = "/resellers/status"
            def __init__(self, submitted): self.submitted = submitted
            def read_form(self): return self.submitted
            def require_session(self): return session
            def require_csrf(self, _session, submitted): return submitted.get("csrf") == session["csrf"]
            def redirect(self, location, cookie=None): self.response = (302, location)
            def send_html(self, content, status=200): self.response = (status, content)

        disable = FakeRequest({"csrf":"owner-csrf","username":"seller_suspend","enabled":"0"})
        panel.Handler.do_POST(disable)
        self.assertEqual(disable.response[0], 302)
        with panel.db() as conn:
            disabled = conn.execute("SELECT enabled FROM admins WHERE username='seller_suspend'").fetchone()[0]
            account = conn.execute("SELECT * FROM users WHERE username='suspend_target'").fetchone()
        self.assertEqual(disabled, 0)
        self.assertEqual(panel.account_should_work(account), (False, "group disabled"))

        enable = FakeRequest({"csrf":"owner-csrf","username":"seller_suspend","enabled":"1"})
        panel.Handler.do_POST(enable)
        self.assertEqual(enable.response[0], 302)
        with panel.db() as conn:
            enabled = conn.execute("SELECT enabled FROM admins WHERE username='seller_suspend'").fetchone()[0]
        self.assertEqual(enabled, 1)
        self.assertEqual(panel.account_should_work(account), (True, "active"))

    def test_owner_is_the_single_admin_and_migration_flattens_resellers(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.execute("DROP INDEX one_panel_owner_idx")
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,can_create_resellers,created_at,updated_at)
                VALUES('legacy_owner',x'01',x'01','owner','',0,NULL,1,1,?,?)""",
                (now, now),
            )
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,can_create_resellers,created_at,updated_at)
                VALUES('legacy_child',x'01',x'01','reseller','legacy_owner',1000,'2099-01-01',1,1,?,?)""",
                (now, now),
            )
        panel.initialize_database()
        with panel.db() as conn:
            owners = conn.execute("SELECT username FROM admins WHERE role='owner'").fetchall()
            legacy_owner = conn.execute("SELECT role,parent_username,can_create_resellers FROM admins WHERE username='legacy_owner'").fetchone()
            child = conn.execute("SELECT role,parent_username,can_create_resellers FROM admins WHERE username='legacy_child'").fetchone()
        self.assertEqual([row["username"] for row in owners], [panel.ADMIN_USERNAME])
        self.assertEqual(tuple(legacy_owner), ("reseller", panel.ADMIN_USERNAME, 0))
        self.assertEqual(tuple(child), ("reseller", panel.ADMIN_USERNAME, 0))

    def test_operational_observations_persist_for_applications_and_purchase_requests(self):
        now = panel.iso_now()
        salt, digest = panel.hash_password("temporary-passphrase")
        with panel.db() as conn:
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,totp_secret,role,parent_username,
                traffic_credit,expires_on,enabled,created_at,updated_at)
                VALUES('seller_note_test',?,?,?,'reseller',?,10000000000,'2099-01-01',1,?,?)""",
                (salt, digest, "", panel.ADMIN_USERNAME, now, now),
            )
            conn.execute(
                """INSERT INTO reseller_applications(bot_owner,telegram_id,requested_parent,
                status,created_at,updated_at) VALUES(?,?,?,'pending',?,?)""",
                (panel.ADMIN_USERNAME, "123456789", "seller_note_test", now, now),
            )
            app_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            conn.execute(
                """INSERT INTO service_plans(owner_username,name,duration_minutes,traffic_bytes,
                max_connections,created_at,updated_at) VALUES(?,?,60,1073741824,1,?,?)""",
                (panel.ADMIN_USERNAME, "Plan de prueba", now, now),
            )
            plan_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            conn.execute(
                """INSERT INTO purchase_requests(bot_owner,telegram_id,assigned_reseller,plan_id,
                status,created_at,updated_at) VALUES(?,?,?,?,'pending',?,?)""",
                (panel.ADMIN_USERNAME, "123456789", "seller_note_test", plan_id, now, now),
            )
            purchase_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        owner_session = {"u": panel.ADMIN_USERNAME, "role": "owner", "csrf": "test"}
        seller_session = {"u": "seller_note_test", "role": "reseller", "csrf": "seller-csrf"}
        outsider_session = {"u": "other_seller", "role": "reseller", "csrf": "other-csrf"}
        panel.save_operational_note(owner_session, "application", app_id, "Llamar el lunes")
        panel.save_operational_note(seller_session, "purchase", purchase_id, "Cliente pidió renovar")
        with self.assertRaisesRegex(ValueError, "sin permiso"):
            panel.save_operational_note(outsider_session, "purchase", purchase_id, "No autorizado")
        self.assertIn('name="note"', panel.applications_page(owner_session))
        self.assertIn("Observaciones libres", panel.applications_page(owner_session))
        with panel.db() as conn:
            app_note = conn.execute("SELECT note FROM reseller_applications WHERE id=?", (app_id,)).fetchone()[0]
            purchase_note = conn.execute("SELECT note FROM purchase_requests WHERE id=?", (purchase_id,)).fetchone()[0]
        self.assertEqual(app_note, "Llamar el lunes")
        self.assertEqual(purchase_note, "Cliente pidió renovar")

    def test_reseller_credit_limits_and_account_expiry_are_enforced(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,enabled,created_at,updated_at)
                VALUES('seller',x'01',x'01','reseller','admin',1073741824,'2030-01-01',1,?,?)""",
                (now, now),
            )
        panel.validate_reseller_allocation("seller", 1073741824, "2030-01-01")
        with self.assertRaisesRegex(ValueError, "Not enough reseller credit"):
            panel.validate_reseller_allocation("seller", 1073741825, "2030-01-01")
        with self.assertRaisesRegex(ValueError, "expiry cannot exceed"):
            panel.validate_reseller_allocation("seller", 1, "2030-01-02")

    def test_dashboard_search_and_status_filters_are_scoped_and_escaped(self):
        panel.sample_accounting = lambda: None
        panel.user_processes = lambda: {"cliente1": [{"ip": "192.0.2.1"}]}
        with panel.db() as conn:
            conn.executemany(
                """INSERT INTO users(username,owner_username,note,expires_on,enabled,
                traffic_limit,used_bytes,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,?,?)""",
                [
                    ("cliente1", "admin", "Pagó enero", "2099-01-01", 1, 0, 0, panel.iso_now(), panel.iso_now()),
                    ("cliente2", "admin", "Revisar renovación", "2000-01-01", 1, 0, 0, panel.iso_now(), panel.iso_now()),
                    ("cliente3", "admin", "Cuenta pausada", "2099-01-01", 0, 0, 0, panel.iso_now(), panel.iso_now()),
                    ("cliente4", "admin", "límite", "2099-01-01", 1, 100, 100, panel.iso_now(), panel.iso_now()),
                ],
            )
            conn.execute(
                """INSERT INTO users(username,owner_username,note,expires_on,enabled,
                traffic_limit,used_bytes,source,created_at,updated_at)
                VALUES(?,?,?,?,?,?,?,?,?,?)""",
                ("prueba1", "admin", "Nota de demo", "2099-01-01", 1, 0, 0, "panel_test", panel.iso_now(), panel.iso_now()),
            )
        session = {"u": "admin", "csrf": "test", "role": "owner"}
        by_note = panel.dashboard(session, search="PAGÓ ENERO")
        self.assertIn("cliente1", by_note)
        self.assertNotIn("cliente2", by_note)
        self.assertIn("Pagó enero", by_note)
        self.assertIn("name=\"q\"", by_note)
        self.assertIn("name=\"status\"", by_note)
        online = panel.dashboard(session, status_filter="online")
        self.assertIn("cliente1", online)
        self.assertNotIn("cliente2", online)
        expired = panel.dashboard(session, status_filter="expired")
        self.assertIn("cliente2", expired)
        self.assertNotIn("cliente1", expired)
        disabled = panel.dashboard(session, status_filter="disabled")
        self.assertIn("cliente3", disabled)
        self.assertNotIn("cliente1", disabled)
        quota = panel.dashboard(session, status_filter="quota")
        self.assertIn("cliente4", quota)
        self.assertNotIn("cliente1", quota)
        tests_only = panel.dashboard(session, kind_filter="tests")
        self.assertIn("prueba1", tests_only)
        self.assertIn('value="tests" selected', tests_only)
        self.assertNotIn("cliente1", tests_only)
        accounts_only = panel.dashboard(session, kind_filter="accounts")
        self.assertIn("cliente1", accounts_only)
        self.assertNotIn("prueba1", accounts_only)
        injection = panel.dashboard(session, search='"><script>alert(1)</script>')
        self.assertNotIn('<script>alert(1)</script>', injection)

    def test_database_context_closes_connection(self):
        conn = panel.db()
        with conn:
            conn.execute("SELECT 1")
        with self.assertRaises(panel.sqlite3.ProgrammingError):
            conn.execute("SELECT 1")

    def test_default_install_does_not_seed_foreign_currency_sales_plans(self):
        with panel.db() as conn:
            count = conn.execute("SELECT COUNT(*) FROM service_plans").fetchone()[0]
        self.assertEqual(count, 0)

    def test_populated_reseller_and_sales_requests_render_in_spanish(self):
        now = panel.iso_now()
        with panel.db() as conn:
            conn.execute(
                """INSERT INTO admins(username,salt,password_hash,role,parent_username,
                traffic_credit,expires_on,created_at,updated_at)
                VALUES('vendedor',x'01',x'01','reseller','admin',10737418240,'2027-01-01',?,?)""",
                (now, now),
            )
            cursor = conn.execute(
                """INSERT INTO service_plans(owner_username,name,duration_minutes,
                traffic_bytes,max_connections,price_label,enabled,created_at,updated_at)
                VALUES('admin','Plan demo',1440,1073741824,1,'$100',1,?,?)""",
                (now, now),
            )
            plan_id = cursor.lastrowid
            conn.execute(
                """INSERT INTO purchase_requests(bot_owner,telegram_id,assigned_reseller,
                plan_id,status,created_at,updated_at) VALUES('admin','12345678','admin',?,'pending',?,?)""",
                (plan_id, now, now),
            )
            conn.execute(
                """INSERT INTO reseller_applications(bot_owner,telegram_id,phone,
                telegram_username,requested_parent,status,created_at,updated_at)
                VALUES('admin','12345678','5492230000000','cliente','admin','pending',?,?)""",
                (now, now),
            )
        session = {"u": panel.ADMIN_USERNAME, "csrf": "test", "role": "owner"}
        for name, rendered in (
            ("resellers", panel.resellers_page(session)),
            ("applications", panel.applications_page(session)),
            ("plans", panel.plans_page(session)),
        ):
            with self.subTest(page=name):
                self.assertNotRegex(rendered, r"[\u0600-\u06ff]")
        applications = panel.applications_page(session)
        self.assertIn("No hay una pasarela de pago integrada.", applications)
        self.assertIn("Observaciones", applications)
        self.assertIn('action="/purchases/fulfill"', applications)
        self.assertNotIn("Confirmar pago recibido", applications)
        self.assertNotIn('/purchases/confirm-payment', applications)
        self.assertIn("Observaciones", panel.user_form(session))
        self.assertIn("Observaciones del revendedor", panel.reseller_form(session))
        self.assertIn('action="/logout"', panel.page("Test", "", session))

    def test_admin_forms_and_customer_credentials_render_in_spanish(self):
        session = {"u": panel.ADMIN_USERNAME, "csrf": "test", "role": "owner"}
        pages = {
            "account": panel.user_form(session),
            "reseller": panel.reseller_form(session),
            "plans": panel.plans_page(session),
            "settings": panel.settings_page(session),
            "clients": panel.clients_page(session),
            "credentials": panel.credential_page(session, "cliente1", "ClaveSegura123", "Cuenta creada"),
            "resellers": panel.resellers_page(session),
            "applications": panel.applications_page(session),
            "audit": panel.audit_page(session),
        }
        for name, rendered in pages.items():
            with self.subTest(page=name):
                self.assertNotRegex(rendered, r"[\u0600-\u06ff]")
                self.assertNotIn('dir="rtl"', rendered)


if __name__ == "__main__":
    unittest.main()
