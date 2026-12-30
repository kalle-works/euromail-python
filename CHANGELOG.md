# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.10.0] - 2026-12-30

### Added

- Checkout takes the buyer's country, which the API now asks for with an account's first purchase: `country`, `company_name`, `tax_number` and `billing_period` on `create_checkout`. Outside the EU, Norway, Iceland and Liechtenstein, paid plans are sold only to businesses, so the business name and tax number are required there. The billing period can be set too.

## [0.9.0] - 2026-12-07

### Added

- `reply_to_thread(mailbox_id, thread_id, ...)` and `send_mailbox_message(mailbox_id, to=..., subject=..., ...)` on `EuroMail` and `AsyncEuroMail`: reply in one of a mailbox's conversations, or send a new message from the mailbox, with optional `cc` and `thread_id`.
- `idempotency_key` on `reply_to_message`, `reply_to_thread` and `send_mailbox_message`. Repeating a send with the same key within 7 days sends nothing and returns the first send. Using the key for a different send raises `ConflictError`. The key goes in the request body and is left out when you don't give one.
- `OutboundMessage.cc`, `thread_id`, `mailbox_message_id` and `recorded`.

### Changed

- The mailbox send result is now called `OutboundMessage`. `MailboxReplyResult` still works as another name for it.

## [0.8.0] - 2026-11-21

### Added

- `update_domain(domain_id, require_tls=...)` on `EuroMail` and `AsyncEuroMail`: change a domain's settings. With `require_tls=True`, mail from the domain is never sent in plain text; a message to a server that offers no TLS fails instead. Only the arguments given are sent. Needs the `domains:manage` scope.
- `Domain.require_tls`: whether the domain requires TLS for delivery.

## [0.7.0] - 2026-10-29

### Added

- `AnalyticsSummary`: `total_hard_bounces`, `total_soft_bounces`, `total_complaints`, `total_rejected`, `complaint_rate_pct` and `unsubscribe_rate_pct`.
- `DomainAnalytics`: `unique_opens`, `unique_clicks`, `delivery_rate` and `bounce_rate`.
- `Email.events`: `get_email` now returns the email's events along with it. The API always sent them, but the SDK threw them away. `Email.transactional_declared` is added as well.
- `Newsletter.stats` (`NewsletterStats`): delivery stats for a sent newsletter, filled in by `get_newsletter`.
- `list_mailbox_threads` returns `ThreadListEntry`, which is a `MailboxMessage` plus the thread's `message_count`, `unread_count`, `sent_count`, `first_message_at` and `last_message_at`.
- `MailboxMessage`: the sender checks and spam verdict that `InboundEmail` already has (`spf_result`, `dkim_result`, `dmarc_result`, `sender_helo`, `sender_hostname`, `sender_hostname_status`, `sender_country`, `sender_country_name`, `sender_service`, `spam_verdict`, `spam_reasons`).
- `InboundRoute.skip_spam_webhooks` and `AgentMailbox.skip_spam_webhooks`.
- `Template.preheader`, `SubAccount.updated_at`, `Subscription.plan_monthly_quota` and `first_payment_at`, `BillingPlan.annual_price_cents`, `stripe_annual_price_id` and `stripe_overage_price_id`.

### Fixed

- `list_dead_letters` raised `TypeError` on every call because `DeadLetter` required an `account_id` that the API does not send. The field has been removed.
- On `AsyncEuroMail`, `get_analytics_timeseries`, `get_analytics_domains` and `list_dead_letters` raised on every call. They iterated over the response envelope instead of its `data`.

### Changed

- Fields the API sends as `null` are now typed `Optional`: the four `AnalyticsSummary` rates and the `DomainAnalytics` rates (an unknown rate is not the same as 0%), `DeadLetter.email_id`, `SubAccount.parent_account_id`, and `Subscription.subscription_status` and `billing_email`.
- Response models take keyword arguments only. Code that builds one positionally, such as a test fake, must name the fields. This release reorders fields and makes some new ones required, so without this change a positional call could build without error and put values in the wrong fields. Request types (`SendEmailParams`, `Attachment`, the signup-form params) are unchanged.

## [0.6.0] - 2026-10-28

### Added

- `Domain`: `dns_checked_at`, `dns_drift_detected_at` and `dns_drift_records`, from the API's DNS monitor. When a verified record stops matching, they say which one and since when.
- `InboundEmail`: the authentication results and sender details the API records (`dkim_result`, `dmarc_result`, `sender_helo`, `sender_hostname`, `sender_hostname_status`, `sender_country`, `sender_country_name`, `sender_service`), plus the spam check (`spam_verdict`, `spam_reasons`).

### Changed

- `Domain.detected_provider` is read only from its own field. The API no longer puts the provider inside `dns_records`, and every stored `dns_records` value is now an object, so the SDK no longer reshapes that field.

## [0.5.1] - 2026-09-23

### Fixed

- Responses with fields this SDK does not know about no longer raise
  `TypeError`. Every model was built straight from the response JSON, so
  each field the API added broke the methods that returned it:
  `get_webhook`, `list_webhooks`, `create_contact_list`,
  `get_analytics_overview`, `list_messages`, `get_newsletter`,
  `get_inbound_route`, `get_inbound_email`, `get_email_links`,
  `get_mailbox_analytics` and others failed on every call. Models, including
  nested ones and list items, now ignore unknown fields on both `EuroMail`
  and `AsyncEuroMail`.
- `InboundEmail` now uses the field names the API sends: `mail_from`,
  `rcpt_to` and `size_bytes`, plus `status`, `updated_at`, the headers and
  the rest of the record. The old `from_address`, `to_addresses` and
  `raw_size` never matched the API, so `get_inbound_email` and
  `list_inbound_emails` could not return anything before this release.
- `generate_insights` no longer fails with `KeyError`. The API does not
  return `period_start`, `period_end` or `model` for a new report, so those
  `InsightReport` fields are now optional.
- `get_domain`, `list_domains` and the other domain methods no longer crash
  on a domain whose DNS provider has been detected. The API stores the
  provider inside `dns_records` as a plain string, and the SDK tried to read
  it as a DNS record (`ValueError`). It is now `Domain.detected_provider`,
  and `dns_records` holds only `DnsRecord` values. A domain whose stored
  `dns_records` is an empty list reads as `{}`.
- `generate_insights` no longer fails when a finding lacks a key. Findings
  are model-generated and the API stores them without validation, so every
  `InsightFinding` field is now optional and defaults to `None`.

### Added

- Models now include fields the API was already returning:
  `Webhook.created_for`, `ContactList.welcome_email_*`,
  `AnalyticsSummary.total_failed`, `total_unique_opens`,
  `total_unique_clicks` and `total_proxy_opens`, `InboundRoute.webhook_id`,
  `Newsletter.tags`, `LinkClickStat.last_clicked_at`,
  `MailboxMessage.direction`, `to_addresses`, `email_id` and `raw_headers`,
  `MailboxAnalytics.sent_messages`, `Contact.welcome_email_sent_at`,
  `Domain.sending_subdomain`, `SignupForm.from_address` and `messages`,
  `BatchResponse.operation_id`, and the scheduling, retry, stream and
  tracking fields on `Email`.

### Changed

- If you build these models yourself, for example in test mocks or with
  positional arguments, these fields changed:
  - `InboundEmail`: `from_address` is now `mail_from`, `to_addresses` is
    now `rcpt_to`, `raw_size` is now `size_bytes`; `subject` is optional;
    `status` and `updated_at` are new required fields.
  - `InsightReport`: the required fields are now `id`, `generated_at` and
    `summary`, in that order; `account_id`, `period_start`, `period_end`
    and `model` moved after them and are optional.
  - `InsightFinding`: all fields are optional.

## [0.5.0] - 2026-09-04

### Added

- `verify_signature()` (in `euromail.webhooks`, also exported from the
  top-level package alongside `DEFAULT_TOLERANCE_SECONDS`) verifies a
  webhook delivery's `X-Euromail-Signature` header against the raw request
  body: `t=<unix_timestamp>,v1=<hex_hmac_sha256>`, constant-time compared,
  with a default 300s timestamp tolerance and support for a secret-rotation
  window carrying more than one `v1` entry.
- `import_suppressions()` / `export_suppressions()` on both `EuroMail` and
  `AsyncEuroMail`: bulk-import up to 10,000 addresses in one call
  (`POST /v1/suppressions/import`) and export the full suppression list as
  CSV (`GET /v1/suppressions/export`). New `ImportSuppressionsResult` type.
- `ForbiddenError`, `NotFoundError`, `ConflictError`, and `ServerError`
  exception classes, so 403/404/409/5xx responses raise something more
  specific than the generic `EuroMailError`.

### Fixed

- `RateLimitError.retry_after` now reads the `Retry-After` HTTP response
  header. It previously read a `retry_after` field from the JSON error
  body, which the API has never sent — every `429` resolved to
  `retry_after=None` regardless of the real wait time.
- `ValidationError` now carries the actual response status (`400` or `422`
  — the API returns validation failures at both, depending on the
  endpoint) instead of assuming `422`.

## [0.4.0] - 2026-07-07

### Added

- Full agent-mailbox parity on both `EuroMail` and `AsyncEuroMail`:
  `reply_to_message`, `list_mailbox_threads`, `get_mailbox_thread`,
  `search_mailbox_messages`, `update_message_labels`,
  `get_message_attachment_urls`, `list_mailbox_contacts`,
  `get_mailbox_analytics`, and `update_auto_responder`.
- New dataclasses/types `MailboxReplyResult`, `MailboxAttachmentUrl`,
  `MailboxContact`, and `MailboxAnalytics` exported from the top-level
  `euromail` package.
- `MailboxMessage` gained `in_reply_to`, `references_header`,
  `attachments_stored`, `attachments_metadata`, `classification`,
  `classification_confidence`, `classified_at`, `leased_until`, and
  `lease_token` fields to match the current server response.
- `AgentMailbox` gained `auto_responder_enabled`, `auto_responder_rules`,
  and `webhook_filters` fields.

## [0.3.0] - 2026-07-07

### Added

- `send_email`/`send_batch` (sync + async): `attachments`, `send_at` (schedule
  delivery), `tracking` (per-email open/click override), `transactional`
  (opt out of the default `List-Unsubscribe`-suppressing behavior for
  marketing/newsletter sends), and `stream` (route through a named message
  stream) — brings the SDK up to date with the current `/v1/emails` API.
  Attachments were previously unsupported by this SDK entirely.
- `send_broadcast` (sync + async): `tracking` and `transactional` overrides.
- New `Attachment` dataclass exported from the top-level `euromail` package.

## [0.2.0] - 2026-04-13

### Added

- Native support for agent mailboxes on both `EuroMail` and `AsyncEuroMail`:
  `create_mailbox`, `list_mailboxes`, `get_mailbox`, `delete_mailbox`,
  `list_messages`, `wait_for_next_message` (long-poll), `delete_message`,
  `ack_message`, `nack_message`.
- New dataclasses `AgentMailbox`, `MailboxMessage`, and `LeasedMessage`
  exported from the top-level `euromail` package.
- `wait_for_next_message` returns `None` on HTTP 408 (no message available
  before the server-side long-poll timeout) instead of raising, so callers
  can simply loop.

## [0.1.0] - 2026-04-13

### Added

- Initial Python SDK for euromail transactional email API
- Synchronous `EuroMail` and asynchronous `AsyncEuroMail` clients
- `get_email_links` and `generate_insights` methods
- Full type definitions for all API resources (emails, domains, contacts, templates, webhooks, newsletters, and more)
- GDPR compliance helpers (`gdpr_export`, `gdpr_erase`)
- Domain verification and DNS record management
- Contact list and signup form management
- Analytics and audit log retrieval
- Suppression list management
- Dead letter queue inspection
- Inbound email routing
- Sub-account management
- `EUROMAIL_API_KEY` environment variable support for client initialization
- `EUROMAIL_API_URL` environment variable support for custom API base URL
