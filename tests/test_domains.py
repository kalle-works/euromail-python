"""Tests for changing a domain's settings."""

from __future__ import annotations

import json

import httpx
import respx

from euromail import AsyncEuroMail, EuroMail

BASE_URL = "https://api.euromail.test"
DOMAIN_ID = "c8e8c5a3-8050-506c-a5fb-de56aceb0032"


def _domain_body(require_tls: bool) -> dict:
    return {
        "data": {
            "id": DOMAIN_ID,
            "account_id": "fc406502-93f9-5e5c-a566-f83d4aa924f2",
            "domain": "mail.example.com",
            "dkim_selector": "em1",
            "dkim_public_key": None,
            "spf_verified": True,
            "dkim_verified": True,
            "dmarc_verified": True,
            "return_path_verified": True,
            "mx_verified": False,
            "inbound_enabled": False,
            "dns_records": {},
            "created_at": "2026-09-22T10:00:00Z",
            "updated_at": "2026-09-22T10:00:00Z",
            "require_tls": require_tls,
        }
    }


@respx.mock
def test_update_domain_patches_only_the_given_settings():
    route = respx.patch(f"{BASE_URL}/v1/domains/{DOMAIN_ID}").mock(
        return_value=httpx.Response(200, json=_domain_body(True))
    )
    with EuroMail(api_key="test", base_url=BASE_URL) as client:
        domain = client.update_domain(DOMAIN_ID, require_tls=True)

    assert json.loads(route.calls.last.request.content) == {"require_tls": True}
    assert domain.require_tls is True


@respx.mock
async def test_async_update_domain_patches_only_the_given_settings():
    route = respx.patch(f"{BASE_URL}/v1/domains/{DOMAIN_ID}").mock(
        return_value=httpx.Response(200, json=_domain_body(False))
    )
    async with AsyncEuroMail(api_key="test", base_url=BASE_URL) as client:
        domain = await client.update_domain(DOMAIN_ID, require_tls=False)

    assert json.loads(route.calls.last.request.content) == {"require_tls": False}
    assert domain.require_tls is False


@respx.mock
def test_sending_subdomain_and_spam_settings():
    body = _domain_body(False)
    body["data"]["sending_subdomain"] = "send"
    domain = respx.put(f"{BASE_URL}/v1/domains/{DOMAIN_ID}/sending-subdomain").mock(
        return_value=httpx.Response(200, json=body)
    )
    mailbox = respx.patch(f"{BASE_URL}/v1/agent-mailboxes/mb").mock(
        return_value=httpx.Response(200, json={"data": {
            "id": "mb", "account_id": "a", "address": "a@example.org", "domain": "example.org",
            "local_part": "a", "created_at": "2026-12-01T10:00:00Z", "display_name": None,
            "skip_spam_webhooks": False,
        }})
    )
    with EuroMail(api_key="test", base_url=BASE_URL) as client:
        flags = {"open_tracking": False, "click_tracking": True}
        tracking = respx.put(f"{BASE_URL}/v1/account/tracking").mock(
            return_value=httpx.Response(200, json={"data": flags})
        )
        defaults = client.set_account_tracking(**flags)
        assert defaults.click_tracking and not defaults.open_tracking
        assert json.loads(tracking.calls.last.request.content) == flags
        changed = client.update_sending_subdomain(DOMAIN_ID, sending_subdomain="send")
        box = client.update_mailbox("mb", skip_spam_webhooks=False)
    assert changed.sending_subdomain == "send"
    assert box.skip_spam_webhooks is False
    assert json.loads(domain.calls.last.request.content) == {"sending_subdomain": "send"}
    assert json.loads(mailbox.calls.last.request.content) == {"skip_spam_webhooks": False}


@respx.mock
async def test_async_sending_subdomain_and_spam_settings():
    body = _domain_body(False)
    body["data"]["sending_subdomain"] = "send"
    domain = respx.put(f"{BASE_URL}/v1/domains/{DOMAIN_ID}/sending-subdomain").mock(
        return_value=httpx.Response(200, json=body)
    )
    mailbox = respx.patch(f"{BASE_URL}/v1/agent-mailboxes/mb").mock(
        return_value=httpx.Response(200, json={"data": {
            "id": "mb", "account_id": "a", "address": "a@example.org", "domain": "example.org",
            "local_part": "a", "created_at": "2026-12-01T10:00:00Z", "display_name": None,
            "skip_spam_webhooks": False,
        }})
    )
    async with AsyncEuroMail(api_key="test", base_url=BASE_URL) as client:
        flags = {"open_tracking": False, "click_tracking": True}
        tracking = respx.put(f"{BASE_URL}/v1/account/tracking").mock(
            return_value=httpx.Response(200, json={"data": flags})
        )
        defaults = await client.set_account_tracking(**flags)
        assert defaults.click_tracking and not defaults.open_tracking
        assert json.loads(tracking.calls.last.request.content) == flags
        changed = await client.update_sending_subdomain(DOMAIN_ID, sending_subdomain="send")
        box = await client.update_mailbox("mb", skip_spam_webhooks=False)
    assert changed.sending_subdomain == "send"
    assert box.skip_spam_webhooks is False
    assert json.loads(domain.calls.last.request.content) == {"sending_subdomain": "send"}
    assert json.loads(mailbox.calls.last.request.content) == {"skip_spam_webhooks": False}
