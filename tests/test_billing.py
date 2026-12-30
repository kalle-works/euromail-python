"""create_checkout sends the buyer's details when given and leaves them out when not."""

from __future__ import annotations

import asyncio
import json

import httpx
import respx

from euromail import AsyncEuroMail, EuroMail

BASE_URL = "https://api.euromail.test"
URLS = {"success_url": "https://a.example", "cancel_url": "https://b.example"}
BUYER = {"country": "CL", "company_name": "Acme SpA", "tax_number": "12.345.678-K"}


def _route():
    return respx.post(f"{BASE_URL}/v1/billing/checkout").mock(
        return_value=httpx.Response(200, json={"data": {"checkout_url": "https://checkout.example/1"}})
    )


@respx.mock
def test_create_checkout_sync():
    route = _route()
    client = EuroMail(api_key="em_test", base_url=BASE_URL)
    client.create_checkout(plan="starter", **URLS)
    assert json.loads(route.calls[0].request.content) == {"plan": "starter", **URLS}
    client.create_checkout(plan="starter", billing_period="annual", **URLS, **BUYER)
    assert json.loads(route.calls[1].request.content) == {
        "plan": "starter",
        "billing_period": "annual",
        **URLS,
        **BUYER,
    }


@respx.mock
def test_create_checkout_async():
    route = _route()

    async def run():
        client = AsyncEuroMail(api_key="em_test", base_url=BASE_URL)
        await client.create_checkout(plan="starter", **URLS, **BUYER)

    asyncio.run(run())
    assert json.loads(route.calls[0].request.content) == {"plan": "starter", **URLS, **BUYER}
