from django.test import Client, TestCase

from nabairqualityd.models import Config


class TestView(TestCase):
    def setUp(self):
        Config.load()

    def test_get_settings(self):
        c = Client()
        response = c.get("/nabairqualityd/settings")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.templates[0].name, "nabairqualityd/settings.html"
        )
        self.assertTrue("config" in response.context)
        self.assertIsNone(response.context["config"].aqicn_token)

    def test_set_token(self):
        c = Client()
        response = c.post(
            "/nabairqualityd/settings", {"aqicn_token": "  abc123  "}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Config.load().aqicn_token, "abc123")

    def test_clear_token(self):
        config = Config.load()
        config.aqicn_token = "abc123"
        config.save()
        c = Client()
        response = c.post("/nabairqualityd/settings", {"aqicn_token": " "})
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(Config.load().aqicn_token)

    def test_other_settings_keep_token(self):
        config = Config.load()
        config.aqicn_token = "abc123"
        config.save()
        c = Client()
        response = c.post(
            "/nabairqualityd/settings", {"index_airquality": "pm25"}
        )
        self.assertEqual(response.status_code, 200)
        config = Config.load()
        self.assertEqual(config.index_airquality, "pm25")
        self.assertEqual(config.aqicn_token, "abc123")
