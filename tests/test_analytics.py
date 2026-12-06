# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Analytics runs without a prompt outside consent regions, and asks inside them."""

from pathlib import Path

from scripts.check_localized_site import read_ui

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CONFIG = (DOCS / "_config.yml").read_text(encoding="utf-8")
HEAD = (DOCS / "_includes" / "head.html").read_text(encoding="utf-8")
SNIPPET = (DOCS / "_includes" / "google-analytics.html").read_text(encoding="utf-8")
BANNER = (DOCS / "_includes" / "consent-banner.html").read_text(encoding="utf-8")
FOOTER = (DOCS / "_includes" / "footer.html").read_text(encoding="utf-8")
LAYOUT = (DOCS / "_layouts" / "default.html").read_text(encoding="utf-8")
CONSENT_JS = (DOCS / "assets" / "js" / "consent.js").read_text(encoding="utf-8")
STYLE = (DOCS / "assets" / "css" / "style.scss").read_text(encoding="utf-8")

CONSENT_KEYS = (
	"cookie_settings",
	"consent_label",
	"consent_text",
	"consent_accept",
	"consent_decline",
)


def test_the_measurement_id_and_production_guard_are_configured() -> None:
	assert "google_analytics: G-3CN00BD8NY" in CONFIG
	guard = "jekyll.environment == 'production' and site.google_analytics"
	assert guard in HEAD
	assert "include google-analytics.html" in HEAD
	assert guard in LAYOUT
	assert guard in FOOTER


def test_analytics_uses_consent_mode_v2_region_defaults() -> None:
	assert 'window.gtag("consent", "default"' in SNIPPET
	assert '"region": consentRegions' in SNIPPET
	assert '"ad_storage": "denied"' in SNIPPET
	assert "allow_google_signals" in SNIPPET
	assert "allow_ad_personalization_signals" in SNIPPET
	# The EEA, the UK, and Switzerland are denied storage by default.
	for code in ("AT", "DE", "FR", "GB", "CH", "NO", "IS", "LI"):
		assert f'"{code}"' in SNIPPET


def test_visitors_outside_consent_regions_are_not_prompted() -> None:
	# A global granted default is what lets analytics run without a banner.
	assert 'var globalState = stored === "denied" ? "denied" : "granted";' in SNIPPET
	assert "if (state && state.timezoneRequiresConsent && !state.stored)" in CONSENT_JS
	assert "window.OM_ANALYTICS_CONSENT" in SNIPPET
	assert "timezoneRequiresConsent" in CONSENT_JS


def test_a_stored_choice_is_shared_by_the_snippet_and_the_banner() -> None:
	assert '"om-analytics-consent"' in SNIPPET
	assert '"om-analytics-consent"' in CONSENT_JS
	assert 'window.gtag("consent", "update"' in CONSENT_JS


def test_the_banner_is_wired_into_the_layout_and_localized() -> None:
	assert "include consent-banner.html" in LAYOUT
	assert "/assets/js/consent.js" in LAYOUT
	assert 'role="region"' in BANNER
	assert "hidden" in BANNER
	assert 'data-consent="granted"' in BANNER
	assert 'data-consent="denied"' in BANNER
	assert "data-cookie-settings" in FOOTER
	ui = read_ui()
	for locale in ("en-US", "zh-CN", "es-419"):
		for key in CONSENT_KEYS:
			assert ui[locale].get(key), f"{locale} is missing {key}"


def test_the_banner_and_footer_control_are_styled_in_both_themes() -> None:
	for selector in (
		".analytics-consent",
		'.analytics-consent button[data-consent="granted"]',
		".footer-link-button",
	):
		assert selector in STYLE
