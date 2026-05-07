# coding=utf-8
#!/usr/bin/env python3

from __future__ import annotations

import random
import time

from requests import Session
from requests.exceptions import RequestException

from libs.user_agents import get_user_agent
from libs.utils import print_error
from libs.utils import print_success

FACEBOOK_URL = "https://www.facebook.com/"
HELP_CONTACT_URL = "https://help.instagram.com/contact/497253480400030"
REPORT_SUBMIT_URL = "https://help.instagram.com/ajax/help/contact/submit/page"
DEFAULT_TIMEOUT = 10
MAX_RETRIES = 3

DEFAULT_PAGE_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "tr-TR,tr;q=0.8,en-US;q=0.5,en;q=0.3",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "DNT": "1",
}

DEFAULT_REPORT_HEADERS = {
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "tr-TR,tr;q=0.8,en-US;q=0.5,en;q=0.3",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded",
    "DNT": "1",
    "Host": "help.instagram.com",
    "Origin": "help.instagram.com",
    "Pragma": "no-cache",
    "Referer": "https://help.instagram.com/contact/497253480400030",
    "TE": "Trailers",
}


def _format_headers(user_agent: str) -> tuple[dict[str, str], dict[str, str]]:
    page_headers = DEFAULT_PAGE_HEADERS.copy()
    report_headers = DEFAULT_REPORT_HEADERS.copy()
    page_headers["User-Agent"] = user_agent
    report_headers["User-Agent"] = user_agent
    return page_headers, report_headers


def _create_session(proxy: str | None) -> Session:
    session = Session()
    if proxy:
        session.proxies = {
            "https": f"https://{proxy}",
            "http": f"http://{proxy}",
        }
    return session


def _extract_value(text: str, prefix: str, suffix: str, error_message: str) -> str:
    if prefix not in text:
        raise ValueError(error_message)
    try:
        return text.split(prefix, 1)[1].split(suffix, 1)[0]
    except IndexError as exc:
        raise ValueError(error_message) from exc


def _fetch_csrf_cookies(session: Session, page_headers: dict[str, str]) -> dict[str, str]:
    response = session.get(FACEBOOK_URL, headers=page_headers, timeout=DEFAULT_TIMEOUT)
    if response.status_code != 200:
        raise ValueError(f"Facebook request failed (status={response.status_code})")
    if '["_js_datr","' not in response.text:
        raise ValueError("CookieErrorJSDatr")

    js_datr = _extract_value(response.text, '["_js_datr","', '",', "CookieParsingError")
    return {"_js_datr": js_datr}


def _fetch_report_tokens(session: Session, page_headers: dict[str, str], page_cookies: dict[str, str]) -> dict[str, str]:
    response = session.get(HELP_CONTACT_URL, cookies=page_cookies, headers=page_headers, timeout=DEFAULT_TIMEOUT)
    if response.status_code != 200:
        raise ValueError(f"Instagram request failed (status={response.status_code})")

    response_cookies = response.cookies.get_dict()
    if "datr" not in response_cookies:
        raise ValueError("CookieErrorDatr")

    text = response.text
    if '["LSD",[],{"token":"' not in text:
        raise ValueError("CookieErrorLSD")

    required_tokens = {
        '"__spin_r":': "CookieErrorSpinR",
        '"__spin_b":': "CookieErrorSpinB",
        '"__spin_t":': "CookieErrorSpinT",
        '"server_revision":': "CookieErrorRev",
        '"hsi":': "CookieErrorHsi",
    }
    for prefix, error_label in required_tokens.items():
        if prefix not in text:
            raise ValueError(error_label)

    return {
        "lsd": _extract_value(text, '["LSD",[],{"token":"', '"},', "CookieParsingError"),
        "spin_r": _extract_value(text, '"__spin_r":', ",", "CookieParsingError"),
        "spin_b": _extract_value(text, '"__spin_b":', ",", "CookieParsingError").replace('"', ""),
        "spin_t": _extract_value(text, '"__spin_t":', ",", "CookieParsingError"),
        "hsi": _extract_value(text, '"hsi":', ",", "CookieParsingError").replace('"', ""),
        "rev": _extract_value(text, '"server_revision":', ",", "CookieParsingError").replace('"', ""),
        "datr": response_cookies["datr"],
    }


def _build_profile_form(username: str, tokens: dict[str, str]) -> dict[str, str]:
    return {
        "jazoest": "2723",
        "lsd": tokens["lsd"],
        "instagram_username": username,
        "Field241164302734019_iso2_country_code": "IN",
        "Field241164302734019": "India",
        "support_form_id": "497253480400030",
        "support_form_hidden_fields": "{}",
        "support_form_fact_false_fields": "[]",
        "__user": "0",
        "__a": "1",
        "__dyn": "7xe6Fo4SQ1PyUhxOnFwn84a2i5U4e1Fx-ey8kxx0LxW0DUeUhw5cx60Vo1upE4W0OE2WxO0SobEa81Vrzo5-0jx0Fwww6DwtU6e",
        "__csr": "",
        "__req": "d",
        "__beoa": "0",
        "__pc": "PHASED:DEFAULT",
        "dpr": "1",
        "__rev": tokens["rev"],
        "__s": "5gbxno:2obi73:56i3vc",
        "__hsi": tokens["hsi"],
        "__comet_req": "0",
        "__spin_r": tokens["spin_r"],
        "__spin_b": tokens["spin_b"],
        "__spin_t": tokens["spin_t"],
    }


def _build_video_form(video_url: str, tokens: dict[str, str]) -> dict[str, str]:
    return {
        "jazoest": "2723",
        "lsd": tokens["lsd"],
        "sneakyhidden": "",
        "Field419623844841592": video_url,
        "Field1476905342523314_iso2_country_code": "IN",
        "Field1476905342523314": "India",
        "support_form_id": "440963189380968",
        "support_form_hidden_fields": '{"423417021136459":false,"419623844841592":false,"754839691215928":false,"1476905342523314":false,"284770995012493":true,"237926093076239":false}',
        "support_form_fact_false_fields": "[]",
        "__user": "0",
        "__a": "1",
        "__dyn": "7xe6Fo4SQ1PyUhxOnFwn84a2i5U4e1Fx-ey8kxx0LxW0DUeUhw5cx60Vo1upE4W0OE2WxO0SobEa81Vrzo5-0jx0Fwww6DwtU6e",
        "__csr": "",
        "__req": "d",
        "__beoa": "0",
        "__pc": "PHASED:DEFAULT",
        "dpr": "1",
        "__rev": tokens["rev"],
        "__s": "5gbxno:2obi73:56i3vc",
        "__hsi": tokens["hsi"],
        "__comet_req": "0",
        "__spin_r": tokens["spin_r"],
        "__spin_b": tokens["spin_b"],
        "__spin_t": tokens["spin_t"],
    }


def _submit_report(session: Session, headers: dict[str, str], cookies: dict[str, str], form_data: dict[str, str]) -> None:
    response = session.post(REPORT_SUBMIT_URL, data=form_data, headers=headers, cookies=cookies, timeout=DEFAULT_TIMEOUT)
    if response.status_code != 200:
        raise ValueError(f"Report submission failed (status={response.status_code})")


def report_profile_attack(username: str, proxy: str | None = None) -> None:
    for attempt in range(1, MAX_RETRIES + 1):
        session = _create_session(proxy)
        user_agent = get_user_agent()
        page_headers, report_headers = _format_headers(user_agent)

        try:
            page_cookies = _fetch_csrf_cookies(session, page_headers)
            tokens = _fetch_report_tokens(session, page_headers, page_cookies)
            form_data = _build_profile_form(username, tokens)
            _submit_report(session, report_headers, {"datr": tokens["datr"]}, form_data)
            print_success("Successfully reported!")
            time.sleep(random.uniform(1.0, 3.0))
            return
        except (RequestException, ValueError) as exc:
            if attempt < MAX_RETRIES:
                print_error(f"Attempt {attempt} failed, retrying...", exc)
                time.sleep(random.uniform(1.0, 3.0))
                continue
            print_error("Reporting failed:", exc)


def report_video_attack(video_url: str, proxy: str | None = None) -> None:
    for attempt in range(1, MAX_RETRIES + 1):
        session = _create_session(proxy)
        user_agent = get_user_agent()
        page_headers, report_headers = _format_headers(user_agent)

        try:
            page_cookies = _fetch_csrf_cookies(session, page_headers)
            tokens = _fetch_report_tokens(session, page_headers, page_cookies)
            form_data = _build_video_form(video_url, tokens)
            _submit_report(session, report_headers, {"datr": tokens["datr"]}, form_data)
            print_success("Successfully reported!")
            time.sleep(random.uniform(1.0, 3.0))
            return
        except (RequestException, ValueError) as exc:
            if attempt < MAX_RETRIES:
                print_error(f"Attempt {attempt} failed, retrying...", exc)
                time.sleep(random.uniform(1.0, 3.0))
                continue
            print_error("Reporting failed:", exc)
