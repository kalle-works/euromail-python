"""Type definitions for the EuroMail SDK."""

from __future__ import annotations

import dataclasses
import functools
import types
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import (
    Any,
    Generic,
    Literal,
    Optional,
    TypedDict,
    TypeVar,
    Union,
    get_args,
    get_origin,
    get_type_hints,
)

EmailStatus = Literal[
    "queued", "processing", "sent", "delivered", "bounced", "failed", "rejected"
]

EmailEventType = Literal[
    "queued",
    "processing",
    "sent",
    "delivered",
    "bounced",
    "deferred",
    "opened",
    "clicked",
    "complained",
    "unsubscribed",
]

WebhookEventType = Literal[
    "sent",
    "delivered",
    "bounced",
    "opened",
    "clicked",
    "complained",
    "email.inbound",
    "account.auto_paused",
    "insights.generated",
]

SuppressionReason = Literal["hard_bounce", "complaint", "manual", "unsubscribe", "fbl"]

T = TypeVar("T")


@dataclass
class Attachment:
    filename: str
    content: str
    """Base64-encoded file content."""
    content_type: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "filename": self.filename,
            "content": self.content,
            "content_type": self.content_type,
        }


@dataclass
class SendEmailParams:
    from_address: str
    to: "str | list[str]"
    subject: Optional[str] = None
    cc: Optional[list[str]] = None
    bcc: Optional[list[str]] = None
    reply_to: Optional[str] = None
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    template_alias: Optional[str] = None
    template_data: Optional[dict[str, Any]] = None
    headers: Optional[dict[str, str]] = None
    tags: Optional[list[str]] = None
    metadata: Optional[dict[str, str]] = None
    idempotency_key: Optional[str] = None
    attachments: Optional[list[Attachment]] = None
    send_at: Optional[str] = None
    """Schedule delivery for a future RFC 3339 timestamp."""
    tracking: Optional[bool] = None
    """Per-email open/click tracking override. Omit to use the account default."""
    transactional: Optional[bool] = None
    """Whether this is a transactional email. The server defaults this to `True`,
    which omits `List-Unsubscribe` headers so Gmail routes the message to Primary
    instead of Promotions. Set to `False` for marketing/newsletter emails that
    need one-click unsubscribe."""
    stream: Optional[str] = None
    """Message stream slug. Routes this email through the named stream, enabling
    separate reputation tracking for transactional vs. marketing email. Defaults
    to `"transactional"`; the stream must exist on the account."""

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "from": self.from_address,
            "to": self.to,
        }
        if self.subject is not None:
            d["subject"] = self.subject
        if self.cc is not None:
            d["cc"] = self.cc
        if self.bcc is not None:
            d["bcc"] = self.bcc
        if self.reply_to is not None:
            d["reply_to"] = self.reply_to
        if self.html_body is not None:
            d["html_body"] = self.html_body
        if self.text_body is not None:
            d["text_body"] = self.text_body
        if self.template_alias is not None:
            d["template_alias"] = self.template_alias
        if self.template_data is not None:
            d["template_data"] = self.template_data
        if self.headers is not None:
            d["headers"] = self.headers
        if self.tags is not None:
            d["tags"] = self.tags
        if self.metadata is not None:
            d["metadata"] = self.metadata
        if self.idempotency_key is not None:
            d["idempotency_key"] = self.idempotency_key
        if self.attachments is not None:
            d["attachments"] = [a.to_dict() for a in self.attachments]
        if self.send_at is not None:
            d["send_at"] = self.send_at
        if self.tracking is not None:
            d["tracking"] = self.tracking
        if self.transactional is not None:
            d["transactional"] = self.transactional
        if self.stream is not None:
            d["stream"] = self.stream
        return d


@dataclass(kw_only=True)
class Email:
    id: str
    account_id: str
    message_id: str
    from_address: str
    to_address: str
    subject: str
    status: EmailStatus
    attempts: int
    max_attempts: int
    created_at: str
    updated_at: str
    domain_id: Optional[str] = None
    cc: Optional[list[str]] = None
    bcc: Optional[list[str]] = None
    reply_to: Optional[str] = None
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    template_id: Optional[str] = None
    template_data: Optional[dict[str, Any]] = None
    headers: dict[str, str] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)
    error_message: Optional[str] = None
    smtp_response: Optional[str] = None
    sent_at: Optional[str] = None
    scheduled_at: Optional[str] = None
    next_retry_at: Optional[str] = None
    delivery_started_at: Optional[str] = None
    idempotency_key: Optional[str] = None
    operation_id: Optional[str] = None
    stream_id: Optional[str] = None
    sending_ip: Optional[str] = None
    tracking_override: Optional[bool] = None
    suppress_list_management_header: bool = False
    attachments: Optional[Any] = None
    transactional_declared: bool = False
    """The sender declared the send transactional; only such a send reaches an
    address that unsubscribed."""
    events: list[EmailEvent] = field(default_factory=list)
    """The email's delivery and engagement events. Filled by `get_email`;
    empty on emails from `list_emails`."""


@dataclass(kw_only=True)
class EmailEvent:
    id: str
    email_id: str
    account_id: str
    event_type: EmailEventType
    created_at: str
    bounce_type: Optional[str] = None
    bounce_category: Optional[str] = None
    remote_mta: Optional[str] = None
    diagnostic_code: Optional[str] = None
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    link_url: Optional[str] = None
    raw_payload: Optional[dict[str, Any]] = None


@dataclass(kw_only=True)
class SendEmailResponse:
    id: str
    message_id: str
    status: EmailStatus
    to: str
    created_at: str
    sandbox: bool = False
    scheduled_at: Optional[str] = None


@dataclass(kw_only=True)
class BatchError:
    index: int
    error: str


@dataclass(kw_only=True)
class BatchResponse:
    data: list[SendEmailResponse]
    errors: list[BatchError] = field(default_factory=list)
    operation_id: Optional[str] = None


@dataclass(kw_only=True)
class Template:
    id: str
    account_id: str
    alias: str
    name: str
    subject: str
    created_at: str
    updated_at: str
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    preheader: Optional[str] = None
    """Inbox preview text shown after the subject."""


@dataclass(kw_only=True)
class DnsRecord:
    type: str
    host: str
    value: str
    priority: Optional[int] = None


@dataclass(kw_only=True)
class Domain:
    id: str
    account_id: str
    domain: str
    dkim_selector: str
    dkim_public_key: Optional[str]
    spf_verified: bool
    dkim_verified: bool
    dmarc_verified: bool
    return_path_verified: bool
    mx_verified: bool
    inbound_enabled: bool
    dns_records: dict[str, DnsRecord]
    created_at: str
    updated_at: str
    mx_verified_at: Optional[str] = None
    verified_at: Optional[str] = None
    tracking_domain: Optional[str] = None
    tracking_domain_verified: bool = False
    tracking_domain_verified_at: Optional[str] = None
    sending_subdomain: Optional[str] = None
    detected_provider: Optional[str] = None
    """DNS host detected for the domain (e.g. `"cloudflare"`), if any."""
    require_tls: bool = False
    """When true, mail from this domain is never sent unencrypted; see `update_domain`."""
    dns_checked_at: Optional[str] = None
    """Last time the DNS monitor checked this verified domain."""
    dns_drift_detected_at: Optional[str] = None
    """When a verified record first stopped matching; `None` while they match.
    Sending is not blocked while this is set."""
    dns_drift_records: list[str] = field(default_factory=list)
    """Which records stopped matching: any of `spf`, `dkim`, `return_path`."""


@dataclass(kw_only=True)
class VerificationCheck:
    verified: bool
    detail: str


@dataclass(kw_only=True)
class DomainVerificationResult:
    domain: Domain
    checks: dict[str, VerificationCheck] = field(default_factory=dict)


@dataclass(kw_only=True)
class Webhook:
    id: str
    account_id: str
    url: str
    events: list[WebhookEventType]
    is_active: bool
    created_at: str
    updated_at: str
    failure_count: int = 0
    secret: Optional[str] = None
    last_success_at: Optional[str] = None
    last_failure_at: Optional[str] = None
    last_failure_reason: Optional[str] = None
    created_for: Optional[str] = None
    """What created this webhook: `None` when you added it directly,
    `"inbound_route"` when it carries an inbound route's URL."""


@dataclass(kw_only=True)
class Suppression:
    id: str
    account_id: str
    email_address: str
    reason: SuppressionReason
    created_at: str
    source_email_id: Optional[str] = None


@dataclass(kw_only=True)
class ImportSuppressionsResult:
    """Result of a bulk suppression import (`POST /v1/suppressions/import`)."""

    inserted: int
    total_requested: int
    invalid_addresses: list[str]


@dataclass(kw_only=True)
class AccountTracking:
    open_tracking: bool
    click_tracking: bool


@dataclass(kw_only=True)
class Account:
    open_tracking: Optional[bool] = None
    click_tracking: Optional[bool] = None
    id: str
    name: str
    email: str
    plan: str
    monthly_quota: int
    emails_sent_this_month: int
    quota_reset_at: str
    created_at: str


@dataclass(kw_only=True)
class SubAccount:
    id: str
    name: str
    email: str
    plan: str
    monthly_quota: int
    emails_sent_this_month: int
    is_active: bool
    created_at: str
    updated_at: str
    parent_account_id: Optional[str] = None


@dataclass(kw_only=True)
class PaginatedResponse(Generic[T]):
    data: list[T]
    page: int
    per_page: int
    total: int
    total_pages: int


@dataclass(kw_only=True)
class ContactList:
    id: str
    account_id: str
    name: str
    double_opt_in: bool
    created_at: str
    updated_at: str
    contact_count: int = 0
    description: Optional[str] = None
    welcome_email_enabled: bool = False
    welcome_email_subject: Optional[str] = None
    welcome_email_html_body: Optional[str] = None
    welcome_email_text_body: Optional[str] = None
    welcome_email_template_id: Optional[str] = None
    welcome_email_from_address: Optional[str] = None
    welcome_email_delay_seconds: int = 0


@dataclass(kw_only=True)
class Contact:
    id: str
    list_id: str
    email: str
    status: str
    created_at: str
    account_id: Optional[str] = None
    metadata: Optional[dict[str, str]] = None
    subscribed_at: Optional[str] = None
    unsubscribed_at: Optional[str] = None
    welcome_email_sent_at: Optional[str] = None


@dataclass(kw_only=True)
class BulkAddContactsResponse:
    inserted: int
    total_requested: int


@dataclass(kw_only=True)
class AnalyticsPeriod:
    from_date: str
    to_date: str
    period: str


@dataclass(kw_only=True)
class AnalyticsSummary:
    total_sent: int
    total_delivered: int
    total_bounced: int
    total_opens: int
    total_clicks: int
    total_unsubscribes: int
    delivery_rate_pct: Optional[float] = None
    """Delivered share of the sends that reached an outcome (delivered, bounced
    or failed). `None` when no send reached an outcome: the rate is unknown."""
    open_rate_pct: Optional[float] = None
    """Unique opens per delivered send; `None` when nothing was delivered."""
    click_rate_pct: Optional[float] = None
    """Unique clicks per delivered send; `None` when nothing was delivered."""
    bounce_rate_pct: Optional[float] = None
    """Bounced share of the same denominator as `delivery_rate_pct`."""
    complaint_rate_pct: Optional[float] = None
    """Complaints per delivered send; `None` when nothing was delivered."""
    unsubscribe_rate_pct: Optional[float] = None
    """Unsubscribes per delivered send; `None` when nothing was delivered."""
    total_failed: int = 0
    """Sends given up on after retries. Counted with delivered and bounced in
    the denominator of `delivery_rate_pct` and `bounce_rate_pct`."""
    total_unique_opens: int = 0
    """Emails opened at least once; the open-rate numerator. `total_opens`
    counts every open event, including re-opens."""
    total_unique_clicks: int = 0
    """Emails clicked at least once; the click-rate numerator."""
    total_proxy_opens: int = 0
    """Open-pixel fetches by a mail provider's image proxy or scanner. Not part
    of `total_opens` or the open rate."""
    total_hard_bounces: int = 0
    """Bounces the receiving server called permanent; part of `total_bounced`."""
    total_soft_bounces: int = 0
    """Bounces the receiving server called temporary; part of `total_bounced`."""
    total_complaints: int = 0
    """Spam complaints, one per complaining recipient."""
    total_rejected: int = 0
    """Sends stopped before any delivery attempt. Not in any rate's
    denominator: nothing was handed to a receiving server."""


@dataclass(kw_only=True)
class TimeseriesPoint:
    date: str
    sent: Optional[int] = None
    delivered: Optional[int] = None
    bounced: Optional[int] = None
    opens: Optional[int] = None
    clicks: Optional[int] = None


@dataclass(kw_only=True)
class DomainAnalytics:
    domain: str
    sent: int
    delivered: int
    bounced: int
    unique_opens: int
    """Emails opened at least once."""
    unique_clicks: int
    """Emails clicked at least once."""
    delivery_rate: Optional[float] = None
    bounce_rate: Optional[float] = None
    open_rate: Optional[float] = None
    """`None` when nothing was delivered, as are the other rates."""
    click_rate: Optional[float] = None


@dataclass(kw_only=True)
class AuditLog:
    id: str
    account_id: Optional[str]
    action: str
    resource_type: Optional[str]
    created_at: str
    resource_id: Optional[str] = None
    actor_id: Optional[str] = None
    actor_type: Optional[str] = None
    ip_address: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None


@dataclass(kw_only=True)
class WebhookTestResponse:
    message: str
    payload: dict[str, Any]


@dataclass(kw_only=True)
class DeadLetter:
    stream_id: str
    original_stream: str
    failure_reason: str
    attempt_count: int
    last_error: str
    failed_at: str
    payload: dict[str, Any]
    email_id: Optional[str] = None


@dataclass(kw_only=True)
class InboundEmail:
    id: str
    account_id: str
    domain_id: str
    mail_from: str
    """Envelope sender (SMTP `MAIL FROM`)."""
    rcpt_to: list[str]
    """Envelope recipients (SMTP `RCPT TO`)."""
    size_bytes: int
    status: str
    created_at: str
    updated_at: str
    route_id: Optional[str] = None
    message_id: Optional[str] = None
    from_header: Optional[str] = None
    to_header: Optional[str] = None
    cc_header: Optional[str] = None
    subject: Optional[str] = None
    text_body: Optional[str] = None
    html_body: Optional[str] = None
    raw_headers: Optional[Any] = None
    attachments: Optional[Any] = None
    source_ip: Optional[str] = None
    spf_result: Optional[str] = None
    dkim_result: Optional[str] = None
    dmarc_result: Optional[str] = None
    sender_helo: Optional[str] = None
    sender_hostname: Optional[str] = None
    sender_hostname_status: Optional[str] = None
    sender_country: Optional[str] = None
    sender_country_name: Optional[str] = None
    sender_service: Optional[str] = None
    spam_verdict: Optional[str] = None
    """`clean`, `suspect`, `spam`, or `unchecked` when no check could run;
    `None` for messages received before verdicts were recorded."""
    spam_reasons: Optional[list[str]] = None
    """The evidence behind the verdict as stable codes, worst first."""
    webhook_delivered_at: Optional[str] = None
    error_message: Optional[str] = None


@dataclass(kw_only=True)
class InboundRoute:
    id: str
    account_id: str
    domain_id: str
    pattern: str
    match_type: str
    priority: int
    is_active: bool
    created_at: str
    updated_at: str
    webhook_url: Optional[str] = None
    webhook_id: Optional[str] = None
    """The webhook that delivers this route's mail, once it has one."""
    skip_spam_webhooks: bool = False
    """Skip webhooks for messages judged spam; they are still stored."""


# ---- API Key Types ----

@dataclass(kw_only=True)
class ApiKey:
    id: str
    name: str
    key_prefix: str
    scopes: list[str]
    is_active: bool
    created_at: str
    last_used_at: Optional[str] = None


@dataclass(kw_only=True)
class ApiKeyCreated(ApiKey):
    """Returned only at creation time. Store `key` securely."""
    key: str = ""


# ---- Newsletter Types ----

@dataclass(kw_only=True)
class Newsletter:
    id: str
    account_id: str
    subject: str
    from_address: str
    status: str
    created_at: str
    updated_at: str
    list_id: Optional[str] = None
    html_body: Optional[str] = None
    text_body: Optional[str] = None
    template_id: Optional[str] = None
    template_data: Optional[dict[str, Any]] = None
    reply_to: Optional[str] = None
    operation_id: Optional[str] = None
    scheduled_at: Optional[str] = None
    sent_at: Optional[str] = None
    total_recipients: Optional[int] = None
    tags: list[str] = field(default_factory=list)
    stats: Optional[NewsletterStats] = None
    """Delivery stats once the newsletter has been sent. Filled by
    `get_newsletter`; `None` on drafts and on newsletters from other calls."""


@dataclass(kw_only=True)
class NewsletterStats:
    total_recipients: int
    delivered: int
    opened: int
    clicked: int
    bounced: int
    unsubscribed: int


@dataclass(kw_only=True)
class NewsletterSendResponse:
    operation_id: str
    total_recipients: int
    message: str


# ---- Broadcast Types ----

@dataclass(kw_only=True)
class BroadcastResponse:
    operation_id: str
    total_recipients: int
    message: str


# ---- Email Validation Types ----

Deliverable = Literal["yes", "no", "unknown"]


@dataclass(kw_only=True)
class EmailValidation:
    email: str
    valid: bool
    deliverable: str
    is_disposable: bool
    is_role: bool
    is_free: bool
    mx_found: bool
    reason: Optional[str] = None


# ---- Operation Types ----

OperationType = Literal["broadcast", "newsletter_send", "bulk_import"]
OperationStatus = Literal["pending", "processing", "completed", "failed"]


@dataclass(kw_only=True)
class Operation:
    id: str
    account_id: str
    operation_type: str
    status: str
    total_items: int
    completed_items: int
    failed_items: int
    created_at: str
    updated_at: str
    expires_at: str
    error_summary: Optional[dict[str, Any]] = None
    metadata: Optional[dict[str, Any]] = None
    completed_at: Optional[str] = None


# ---- Billing Types ----

@dataclass(kw_only=True)
class BillingPlan:
    plan: str
    monthly_quota: int
    max_domains: int
    max_templates: int
    max_webhooks: int
    max_contact_lists: int
    max_sub_accounts: int
    tracking_enabled: bool
    price_cents: int
    annual_price_cents: int
    stripe_price_id: Optional[str] = None
    stripe_annual_price_id: Optional[str] = None
    stripe_overage_price_id: Optional[str] = None
    """Price billed per email beyond `monthly_quota`; `None` when the plan has
    no overage billing."""


@dataclass(kw_only=True)
class SubscriptionLimits:
    max_domains: int
    max_templates: int
    max_webhooks: int
    tracking_enabled: bool
    price_cents: int


@dataclass(kw_only=True)
class Subscription:
    plan: str
    monthly_quota: int
    """The ceiling a send is held to. Until a non-zero invoice settles it is
    the free allowance, below `plan_monthly_quota`."""
    plan_monthly_quota: int
    """What the plan includes."""
    emails_sent_this_month: int
    limits: SubscriptionLimits
    subscription_status: Optional[str] = None
    billing_email: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    trial_ends_at: Optional[str] = None
    first_payment_at: Optional[str] = None


# ---- GDPR Types ----

@dataclass(kw_only=True)
class GdprExport:
    email_address: str
    emails: list[dict[str, Any]]
    events: list[dict[str, Any]]
    suppressions: list[dict[str, Any]]
    unsubscribe_events: list[dict[str, Any]]
    inbound_emails: list[dict[str, Any]]


@dataclass(kw_only=True)
class GdprEraseResult:
    email_address: str
    rows_deleted: int
    message: str


# ---- Signup Form Types ----

@dataclass(kw_only=True)
class SignupForm:
    id: str
    account_id: str
    list_id: str
    slug: str
    title: str
    custom_fields: list[dict[str, Any]]
    theme: dict[str, Any]
    is_active: bool
    form_url: str
    embed_code: str
    created_at: str
    updated_at: str
    description: Optional[str] = None
    success_message: Optional[str] = None
    redirect_url: Optional[str] = None
    from_address: Optional[str] = None
    messages: Optional[dict[str, Any]] = None


@dataclass
class CreateSignupFormParams:
    list_id: str
    title: str
    description: Optional[str] = None
    success_message: Optional[str] = None
    redirect_url: Optional[str] = None
    custom_fields: Optional[list[dict[str, Any]]] = None
    theme: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "list_id": self.list_id,
            "title": self.title,
        }
        if self.description is not None:
            d["description"] = self.description
        if self.success_message is not None:
            d["success_message"] = self.success_message
        if self.redirect_url is not None:
            d["redirect_url"] = self.redirect_url
        if self.custom_fields is not None:
            d["custom_fields"] = self.custom_fields
        if self.theme is not None:
            d["theme"] = self.theme
        return d


# ---- Link Click Stats ----

@dataclass(kw_only=True)
class LinkClickStat:
    url: str
    clicks: int
    unique_clicks: int
    last_clicked_at: Optional[str] = None


# ---- Insight Types ----

InsightSeverity = Literal["info", "warn", "critical"]
InsightArea = Literal["deliverability", "reputation", "performance", "security"]


@dataclass(kw_only=True)
class InsightFinding:
    # Findings are model-generated JSON the API stores without validating,
    # so any of these can be missing.
    severity: Optional[str] = None
    area: Optional[str] = None
    observation: Optional[str] = None
    recommendation: Optional[str] = None


@dataclass(kw_only=True)
class InsightReport:
    id: str
    generated_at: str
    summary: str
    findings: list[InsightFinding] = field(default_factory=list)
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    # Not returned by `generate_insights()`; kept for reports read elsewhere.
    account_id: Optional[str] = None
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    model: Optional[str] = None
    raw_markdown: Optional[str] = None
    acknowledged_at: Optional[str] = None


# ---- Agent Mailboxes ----


@dataclass(kw_only=True)
class AgentMailbox:
    id: str
    account_id: str
    local_part: str
    domain: str
    address: str
    display_name: Optional[str]
    created_at: str
    auto_responder_enabled: bool = False
    auto_responder_rules: Any = None
    webhook_filters: Optional[Any] = None
    skip_spam_webhooks: bool = False
    """Skip webhooks for messages judged spam; they are still stored."""


@dataclass(kw_only=True)
class MailboxMessage:
    id: str
    mailbox_id: str
    account_id: str
    mail_from: str
    size_bytes: int
    created_at: str
    message_id: Optional[str] = None
    from_header: Optional[str] = None
    reply_to: Optional[str] = None
    subject: Optional[str] = None
    text_body: Optional[str] = None
    html_body: Optional[str] = None
    thread_id: Optional[str] = None
    labels: list[str] = field(default_factory=list)
    read_at: Optional[str] = None
    in_reply_to: Optional[str] = None
    references_header: Optional[str] = None
    attachments_stored: bool = False
    attachments_metadata: Optional[Any] = None
    classification: Optional[str] = None
    classification_confidence: Optional[float] = None
    classified_at: Optional[str] = None
    leased_until: Optional[str] = None
    lease_token: Optional[str] = None
    raw_headers: Optional[Any] = None
    direction: str = "inbound"
    """`"inbound"` for mail the mailbox received, `"outbound"` for mail sent
    from it (a reply or a new message)."""
    to_addresses: list[str] = field(default_factory=list)
    """Recipients (To and Cc) of an outbound message; empty for inbound."""
    email_id: Optional[str] = None
    """The sent email an outbound message created."""
    spf_result: Optional[str] = None
    """Sender checks for a received message, as on `InboundEmail`; `None` on
    outbound rows and on messages received before they were recorded."""
    dkim_result: Optional[str] = None
    dmarc_result: Optional[str] = None
    sender_helo: Optional[str] = None
    sender_hostname: Optional[str] = None
    sender_hostname_status: Optional[str] = None
    sender_country: Optional[str] = None
    sender_country_name: Optional[str] = None
    sender_service: Optional[str] = None
    spam_verdict: Optional[str] = None
    """`clean`, `suspect`, `spam`, or `unchecked`, as on `InboundEmail`; `None`
    on outbound rows and on messages received before verdicts were recorded."""
    spam_reasons: Optional[list[str]] = None
    """The evidence behind the verdict as stable codes, worst first."""


@dataclass(kw_only=True)
class ThreadListEntry(MailboxMessage):
    """One row of the thread list: the newest message in the thread, plus
    counts over the whole thread."""

    message_count: int
    unread_count: int
    sent_count: int
    first_message_at: str
    last_message_at: str


@dataclass(kw_only=True)
class LeasedMessage:
    data: MailboxMessage
    lease_token: str
    lease_expires_at: str


@dataclass(kw_only=True)
class OutboundMessage:
    """A message sent from an agent mailbox: the result of `reply_to_message`,
    `reply_to_thread` and `send_mailbox_message`."""

    id: str
    """The sent email, as returned by `get_email`."""
    status: str
    message_id: str
    to: str
    subject: str
    cc: list[str] = field(default_factory=list)
    thread_id: Optional[str] = None
    """The mailbox conversation the message belongs to."""
    mailbox_message_id: Optional[str] = None
    """The message as recorded in the mailbox's thread; `None` when it could
    not be recorded."""
    recorded: Optional[bool] = None
    """Whether the message was recorded in the mailbox's thread."""


MailboxReplyResult = OutboundMessage
"""Former name of `OutboundMessage`, kept so existing imports keep working."""


class MailboxAttachmentUrl(TypedDict, total=False):
    """A pre-signed attachment download URL.

    When a message's attachments were persisted to object storage, each item
    has ``filename``, ``content_type``, ``size``, ``url``, and
    ``expires_in_seconds`` (1-hour expiry). If the attachments were never
    persisted, the server falls back to returning the raw stored metadata
    array, which may omit ``url``/``expires_in_seconds`` or carry different
    fields — hence every key here is optional.
    """

    filename: str
    content_type: str
    size: int
    url: str
    expires_in_seconds: int


@dataclass(kw_only=True)
class MailboxContact:
    email: str
    message_count: int
    last_seen: str
    display_name: Optional[str] = None


@dataclass(kw_only=True)
class MailboxAnalytics:
    total_messages: int
    unread_messages: int
    total_threads: int
    messages_today: int
    messages_this_week: int
    sent_messages: int = 0
    """Messages sent from the mailbox. Not counted in `total_messages`."""


@dataclass
class UpdateSignupFormParams:
    title: Optional[str] = None
    description: Optional[str] = None
    success_message: Optional[str] = None
    redirect_url: Optional[str] = None
    custom_fields: Optional[list[dict[str, Any]]] = None
    theme: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {}
        if self.title is not None:
            d["title"] = self.title
        if self.description is not None:
            d["description"] = self.description
        if self.success_message is not None:
            d["success_message"] = self.success_message
        if self.redirect_url is not None:
            d["redirect_url"] = self.redirect_url
        if self.custom_fields is not None:
            d["custom_fields"] = self.custom_fields
        if self.theme is not None:
            d["theme"] = self.theme
        return d


# ---- Response parsing ----

_Model = TypeVar("_Model")


def from_dict(cls: type[_Model], data: Mapping[str, Any]) -> _Model:
    """Build a response model from API JSON.

    Keys the model has no field for are dropped, so a field the API adds
    later does not break older SDK versions. Fields typed as another model,
    or as a list or dict of models, are built the same way.
    """
    hints = _field_hints(cls)
    kwargs = {
        name: _convert(hint, data[name]) for name, hint in hints.items() if name in data
    }
    return cls(**kwargs)


@functools.lru_cache(maxsize=None)
def _field_hints(cls: type) -> dict[str, Any]:
    resolved = get_type_hints(cls)
    return {f.name: resolved[f.name] for f in dataclasses.fields(cls) if f.init}


def _convert(hint: Any, value: Any) -> Any:
    if value is None:
        return None
    if isinstance(hint, type) and dataclasses.is_dataclass(hint):
        return from_dict(hint, value) if isinstance(value, Mapping) else value
    origin = get_origin(hint)
    if origin is list and isinstance(value, list):
        (item,) = get_args(hint) or (Any,)
        return [_convert(item, v) for v in value]
    if origin is dict and isinstance(value, Mapping):
        _, item = get_args(hint) or (Any, Any)
        return {k: _convert(item, v) for k, v in value.items()}
    if origin is Union or origin is types.UnionType:
        members = [a for a in get_args(hint) if a is not type(None)]
        if len(members) == 1:
            return _convert(members[0], value)
    return value
