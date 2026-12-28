"""Tests for asynchronous InfluxDB output."""

import threading
import unittest
import queue

from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer

from simulator.outputs.influxdb import InfluxDBOutput


class MockInfluxHandler(BaseHTTPRequestHandler):

    def do_POST(self):

        length = int(
            self.headers.get("Content-Length", 0)
        )

        payload = self.rfile.read(length)

        self.server.received.put(
            (self.path, payload)
        )

        self.send_response(
            self.server.response_status
        )

        self.end_headers()

    def log_message(self, *args):
        pass


class InfluxDBTests(unittest.TestCase):

    def setUp(self):

        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0),
            MockInfluxHandler
        )

        self.server.received = queue.Queue()
        self.server.response_status = 204

        self.thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True
        )

        self.thread.start()

        self.config = {
            "enabled": True,
            "host": "127.0.0.1",
            "port": self.server.server_port,
            "database": "marine_simulator",
            "timeout": 1,
            "retry_interval": 0.2
        }

        self.output = InfluxDBOutput(
            self.config
        )

    def tearDown(self):

        self.output.close()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_disabled(self):

        self.output.enabled = False

        self.output.open()

        self.output.submit([
            "test,simulation=true value=1"
        ])

        with self.assertRaises(queue.Empty):

            self.server.received.get(
                timeout=0.5
            )

    def test_http_write(self):

        self.output.open()

        self.output.submit([
            "test,simulation=true value=42"
        ])

        path, payload = (
            self.server.received.get(timeout=3)
        )

        self.assertEqual(
            path,
            "/write?db=marine_simulator"
        )

        self.assertEqual(
            payload,
            b"test,simulation=true value=42"
        )

    def test_multiple_measurements(self):

        self.output.open()

        self.output.submit([
            "temperature,simulation=true value=20",
            "battery,simulation=true voltage=12.8"
        ])

        path, payload = (
            self.server.received.get(timeout=3)
        )

        self.assertEqual(
            len(payload.splitlines()), 2
        )

    def test_recovery(self):

        self.server.response_status = 503

        self.output.open()

        with self.assertLogs(
            "simulator.outputs.influxdb",
            level="INFO"
        ) as logs:

            self.output.submit([
                "test,simulation=true value=1"
            ])

            self.server.received.get(timeout=3)

            self.server.response_status = 204

            self.output.submit([
                "test,simulation=true value=2"
            ])

            path, payload = (
                self.server.received.get(timeout=3)
            )

            self.output.close()

        self.assertEqual(
            payload,
            b"test,simulation=true value=2"
        )

        self.assertTrue(
            any(
                "connection restored" in line
                for line in logs.output
            )
        )


if __name__ == "__main__":
    unittest.main()
