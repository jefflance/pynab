import datetime
import json
import os
import unittest
from unittest import mock

import pytest
from asgiref.sync import async_to_sync

from nabairqualityd import models
from nabairqualityd.nabairqualityd import NabAirqualityd
from nabd.tests.mock import MockWriter, NabdMockTestCase
from nabd.tests.utils import close_old_async_connections

# Live API tests need a personal token, which is never stored in the code.
AQICN_TOKEN = os.environ.get("AQICN_TOKEN")

# Canned aqicn.org answer, so that tests do not depend on the network.
AQICN_OK_RESPONSE = mock.Mock(
    text='{"status":"ok","data":{"city":{"name":"Paris"},'
    '"aqi":42,"iaqi":{"pm25":{"v":42}}}}'
)


@pytest.mark.django_db(transaction=True)
class TestNabAirqualityd(unittest.TestCase):
    def tearDown(self):
        close_old_async_connections()

    @unittest.skipUnless(AQICN_TOKEN, "AQICN_TOKEN is not set")
    def test_fetch_info_data(self):
        config = models.Config.load()
        config.index_airquality = "aqi"
        config.visual_airquality = "always"
        config.latitude = "48.8331"
        config.longitude = "2.3264"
        config.localisation = None
        config.save()
        service = NabAirqualityd()
        info_data = async_to_sync(service.fetch_info_data)(
            ("aqi", "always", "48.8331", "2.3264", AQICN_TOKEN)
        )
        config = models.Config.load()
        self.assertIsNotNone(info_data)
        self.assertTrue("data" in info_data)
        self.assertTrue(info_data["data"] < 4)
        self.assertTrue(info_data["data"] >= 0)
        self.assertIsNotNone(config.localisation)

    def test_perform(self):
        config = models.Config.load()
        config.index_airquality = "aqi"
        config.visual_airquality = "always"
        config.latitude = "48.8331"
        config.longitude = "2.3264"
        config.localisation = None
        config.save()
        service = NabAirqualityd()
        writer = MockWriter()
        service.writer = writer
        config_t = ("aqi", "always", "48.8331", "2.3264", "tok")
        expiration = datetime.datetime(2019, 4, 22, 0, 0, 0)
        with mock.patch("requests.get", return_value=AQICN_OK_RESPONSE):
            async_to_sync(service.perform)(expiration, "today", config_t)
        self.assertEqual(len(writer.written), 2)
        packet = writer.written[0]
        packet_json = json.loads(packet.decode("utf8"))
        self.assertEqual(packet_json["type"], "info")
        self.assertEqual(packet_json["info_id"], "nabairqualityd")
        self.assertTrue("animation" in packet_json)
        packet = writer.written[1]
        packet_json = json.loads(packet.decode("utf8"))
        self.assertEqual(packet_json["type"], "message")
        self.assertTrue("signature" in packet_json)
        self.assertTrue("body" in packet_json)

    def test_fetch_info_data_no_token(self):
        service = NabAirqualityd()
        with mock.patch("requests.get") as get:
            info_data = async_to_sync(service.fetch_info_data)(
                ("aqi", "always", "48.8331", "2.3264", None)
            )
            get.assert_not_called()
        self.assertIsNone(info_data)

    def test_perform_no_token(self):
        service = NabAirqualityd()
        writer = MockWriter()
        service.writer = writer
        config_t = ("aqi", "always", "48.8331", "2.3264", None)
        expiration = datetime.datetime(2019, 4, 22, 0, 0, 0)
        async_to_sync(service.perform)(expiration, "today", config_t)
        self.assertEqual(len(writer.written), 2)
        packet_json = json.loads(writer.written[0].decode("utf8"))
        self.assertEqual(packet_json["type"], "info")
        self.assertFalse("animation" in packet_json)
        packet_json = json.loads(writer.written[1].decode("utf8"))
        self.assertEqual(packet_json["type"], "message")
        self.assertEqual(
            packet_json["body"],
            [{"audio": ["nabairqualityd/no-data-error.mp3"]}],
        )

    def test_asr(self):
        config = models.Config.load()
        config.index_airquality = "aqi"
        config.visual_airquality = "always"
        config.localisation = None
        config.aqicn_token = "tok"
        config.save()
        service = NabAirqualityd()
        writer = MockWriter()
        service.writer = writer
        packet = {
            "type": "asr_event",
            "nlu": {"intent": "nabairqualityd/forecast"},
        }
        with mock.patch("requests.get", return_value=AQICN_OK_RESPONSE):
            async_to_sync(service.process_nabd_packet)(packet)
        self.assertEqual(len(writer.written), 2)
        packet = writer.written[0]
        packet_json = json.loads(packet.decode("utf8"))
        self.assertEqual(packet_json["type"], "info")
        self.assertEqual(packet_json["info_id"], "nabairqualityd")
        self.assertTrue("animation" in packet_json)
        packet = writer.written[1]
        packet_json = json.loads(packet.decode("utf8"))
        self.assertEqual(packet_json["type"], "message")
        self.assertTrue("signature" in packet_json)
        self.assertTrue("body" in packet_json)


@pytest.mark.django_db
class TestNabAirqualitydRun(NabdMockTestCase):
    def tearDown(self):
        NabdMockTestCase.tearDown(self)
        close_old_async_connections()

    def test_connect(self):
        self.do_test_connect(NabAirqualityd)
