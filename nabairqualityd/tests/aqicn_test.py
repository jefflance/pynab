import os
import unittest
from unittest import mock

from nabairqualityd import aqicn

# Live API tests need a personal token, which is never stored in the code.
AQICN_TOKEN = os.environ.get("AQICN_TOKEN")


class TestAQICN(unittest.TestCase):
    def do_test_index(self, index):
        latitude = "48.8331"
        longitude = "2.3264"
        client = aqicn.aqicnClient(AQICN_TOKEN, index, latitude, longitude)
        client.update()
        airquality = client.get_data()
        self.assertTrue(isinstance(airquality, int))
        self.assertTrue(airquality >= 0)
        self.assertTrue(airquality <= 2)
        city = client.get_city()
        self.assertTrue(isinstance(city, str))

    @unittest.skipUnless(AQICN_TOKEN, "AQICN_TOKEN is not set")
    def test_indexes(self):
        for index in range(0, 2):
            self.do_test_index(index)

    def test_no_token(self):
        for token in (None, ""):
            client = aqicn.aqicnClient(token, "aqi", "48.8331", "2.3264")
            with mock.patch("requests.get") as get:
                with self.assertRaises(aqicn.aqicnError):
                    client.update()
                get.assert_not_called()

    def test_token_in_url(self):
        client = aqicn.aqicnClient("tok", "aqi", "48.8331", "2.3264")
        self.assertTrue(client._aqicn_url("1", "2").endswith("?token=tok"))
        self.assertTrue(client._aqicn_url(None, None).endswith("?token=tok"))

    def test_api_error(self):
        client = aqicn.aqicnClient("bad", "aqi", "48.8331", "2.3264")
        response = mock.Mock(text='{"status":"error","data":"Invalid key"}')
        with mock.patch("requests.get", return_value=response):
            with self.assertRaisesRegex(aqicn.aqicnError, "Invalid key"):
                client.update()

    def test_api_ok(self):
        client = aqicn.aqicnClient("tok", "pm25", "48.8331", "2.3264")
        response = mock.Mock(
            text='{"status":"ok","data":{"city":{"name":"Paris"},'
            '"aqi":120,"iaqi":{"pm25":{"v":30}}}}'
        )
        with mock.patch("requests.get", return_value=response):
            client.update()
        self.assertEqual(client.get_data(), 2)
        self.assertEqual(client.get_city(), "Paris")
