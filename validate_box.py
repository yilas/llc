#!/bin/env python3

import logging
import os
import random
import sys
import time

import requests

URL = "https://reservation.affluences.com/api/validateReservation"
TIMEOUT = (5, 15)
HEADERS = {
    'authority': 'reservation.affluences.com',
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'fr',
    'content-type': 'application/json',
    'dnt': '1',
    'origin': 'https://affluences.com',
    'referer': 'https://affluences.com/',
    'sec-ch-ua': '"Chromium";v="110", "Not A(Brand";v="24", "Google Chrome";v="110"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Linux"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36',
}

logger = logging.getLogger(__name__)


def main() -> int:
    logger.info("Starting reservation validation")
    validation_code = os.getenv("VALIDATIONCODE")
    email = os.getenv("EMAIL")

    if not validation_code or not email:
        logger.error("VALIDATIONCODE and EMAIL must be set")
        return 2

    try:
        max_delay = int(os.getenv("MAX_DELAY", "59"))
        if max_delay < 0:
            raise ValueError
    except ValueError:
        logger.error("MAX_DELAY must be a non-negative integer")
        return 2

    logger.info("Configuration validated; MAX_DELAY=%d seconds", max_delay)

    if max_delay:
        delay = random.randint(0, max_delay)
        logger.info("Waiting %d seconds", delay)
        time.sleep(delay)
    else:
        logger.info("Random delay disabled")

    logger.info("Sending POST request to %s (connect timeout=%ss, read timeout=%ss)", URL, *TIMEOUT)
    request_started = time.monotonic()
    try:
        response = requests.post(
            URL,
            headers=HEADERS,
            json={"validationCode": validation_code, "email": email},
            timeout=TIMEOUT,
            allow_redirects=False,
        )
    except requests.exceptions.Timeout:
        logger.error("Request timed out after %.2fs; reservation status is unknown", time.monotonic() - request_started)
        return 1
    except requests.exceptions.RequestException as exc:
        logger.error("Request failed after %.2fs (%s)", time.monotonic() - request_started, type(exc).__name__)
        return 1

    logger.info("HTTP response received: status=%d duration=%.2fs", response.status_code, time.monotonic() - request_started)

    if os.getenv("LOG_RESPONSE", "0") == "1":
        logger.info("HTTP response body: %r", response.text)

    if not 200 <= response.status_code < 300:
        logger.error("Unexpected HTTP status: %d", response.status_code)
        return 1

    logger.info("HTTP request successful; reservation confirmation not independently verified")
    return 0


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    started = time.monotonic()
    exit_code = main()
    logger.log(
        logging.INFO if exit_code == 0 else logging.ERROR,
        "Execution finished: exit_code=%d duration=%.2fs",
        exit_code,
        time.monotonic() - started,
    )
    sys.exit(exit_code)
