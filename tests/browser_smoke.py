"""Opt-in Playwright smoke. Point at an empty disposable loopback instance."""

import argparse
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


def exercise(url):
    if urlsplit(url).hostname not in {"127.0.0.1", "localhost"}:
        raise ValueError("smoke test requires loopback")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.goto(url)
        if page.request.get(url + "/api/v1/contracts").json():
            raise ValueError("smoke test requires an empty state directory")
        page.get_by_role("button", name="Setup", exact=True).click()
        page.get_by_role("button", name="Compile draft").click()
        page.get_by_role("button", name="Save draft").click()
        page.get_by_role("button", name="Review", exact=True).click()
        page.get_by_role("button", name="Approve scope and activate").click()
        page.close()
        new = browser.new_page()
        new.on("pageerror", lambda err: errors.append(str(err)))
        new.goto(url)
        match = new.get_by_role("button").filter(has_text="VERIFIED")
        expect(match.first).to_be_visible(timeout=30000)
        match.first.click()
        expect(new.get_by_role("heading", name="Evidence", exact=True)).to_be_visible()
        new.get_by_role("button", name="Propose compact citations").click()
        new.get_by_role("button", name="Approve change").click()
        expect(new.get_by_text("ACCEPTED", exact=True)).to_be_visible()
        new.get_by_role("button", name="Responsibilities", exact=True).click()
        new.get_by_role("button", name="Pause", exact=True).click()
        expect(new.get_by_text("PAUSED", exact=True)).to_be_visible()
        new.get_by_role("button", name="Settings & usage").click()
        data = new.request.get(url + "/api/v1/export").json()
        assert data["artifacts"] and data["feedback"][0]["state"] == "ACCEPTED"
        assert not errors, errors
        browser.close()
        print(
            "PASS: compile, review, activate, close, return to scheduled result, inspect evidence, accept preference, pause, export"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    exercise(parser.parse_args().url)
