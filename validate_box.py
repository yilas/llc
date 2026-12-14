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

    if max_delay:
        delay = random.randint(0, max_delay)
        logger.info("Waiting %d seconds", delay)
        time.sleep(delay)

    try:
        response = requests.post(
            URL,
            headers=HEADERS,
            json={"validationCode": validation_code, "email": email},
            timeout=TIMEOUT,
            allow_redirects=False,
        )
    except requests.exceptions.Timeout:
        logger.error("Request timed out; reservation status is unknown")
        return 1
    except requests.exceptions.RequestException:
        logger.error("Reservation validation request failed")
        return 1

    if not 200 <= response.status_code < 300:
        logger.error("Unexpected HTTP status: %d", response.status_code)
        return 1

    logger.info("Validation request returned HTTP %d", response.status_code)
    return 0


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )
    sys.exit(main())
