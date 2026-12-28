"""Asynchronous InfluxDB 1.x output adapter."""

import logging
import threading
import urllib.request
import urllib.parse


logger = logging.getLogger(__name__)


class InfluxDBOutput:

    def __init__(self, config):

        self.enabled = config["enabled"]

        self.host = config["host"]
        self.port = config["port"]
        self.database = config["database"]

        self.timeout = config.get("timeout", 3)
        self.retry_interval = config.get(
            "retry_interval", 5
        )

        query = urllib.parse.urlencode({
            "db": self.database
        })

        self.url = (
            f"http://{self.host}:{self.port}"
            f"/write?{query}"
        )

        self._stop = threading.Event()
        self._wake = threading.Event()
        self._lock = threading.Lock()

        self._pending = None
        self._thread = None

    def open(self):

        if not self.enabled:
            return

        if self._thread is not None:
            return

        self._stop.clear()
        self._wake.clear()

        self._thread = threading.Thread(
            target=self._worker,
            name="influxdb-output",
            daemon=True
        )

        self._thread.start()

        logger.info(
            "InfluxDB output enabled: %s",
            self.url
        )

    def close(self):

        self._stop.set()
        self._wake.set()

        if self._thread is not None:

            self._thread.join(
                timeout=self.timeout + 2
            )

            if self._thread.is_alive():
                logger.warning(
                    "InfluxDB worker still stopping"
                )
            else:
                self._thread = None

        with self._lock:
            self._pending = None

    def submit(self, lines):

        if not self.enabled or self._stop.is_set():
            return

        payload = "\n".join(lines)

        if not payload:
            return

        with self._lock:

            # Keep only the latest batch.
            self._pending = payload.encode("utf-8")

        self._wake.set()

    def _worker(self):

        failed = False

        while not self._stop.is_set():

            self._wake.wait(0.5)
            self._wake.clear()

            if self._stop.is_set():
                break

            with self._lock:

                payload = self._pending
                self._pending = None

            if payload is None:
                continue

            try:

                request = urllib.request.Request(
                    self.url,
                    data=payload,
                    method="POST",
                    headers={
                        "Content-Type": "text/plain"
                    }
                )

                with urllib.request.urlopen(
                    request,
                    timeout=self.timeout
                ) as response:

                    if response.status != 204:
                        raise RuntimeError(
                            f"HTTP {response.status}"
                        )

                if failed:

                    logger.info(
                        "InfluxDB connection restored"
                    )

                failed = False

            except Exception as exc:

                if not failed:

                    logger.warning(
                        "InfluxDB unavailable: %s",
                        exc
                    )

                failed = True

                self._stop.wait(
                    self.retry_interval
                )
