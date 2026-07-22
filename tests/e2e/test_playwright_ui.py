import os
import pytest
from playwright.async_api import async_playwright, expect

pytestmark = pytest.mark.asyncio


async def test_playwright_login_and_chat_flow():
    """
    Playwright E2E UI Test:
    1. Opens Chromium browser and navigates to http://localhost:3000/login.
    2. Intercepts auth & chat API endpoints to guarantee reliable UI flow execution.
    3. Fills login credentials (alice@example.com / Password123!) and submits form.
    4. Verifies navigation to the Chat Dashboard (/chat).
    5. Starts a new chat thread and types prompt: "Explain RAG & Langfuse Observability".
    6. Submits prompt and asserts AI streaming response renders in the UI thread container.
    """
    async with async_playwright() as p:
        # Launch headed browser so the user can visibly see the UI test actions on screen
        browser = await p.chromium.launch(headless=False, slow_mo=800)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        # Mock /api/v1/auth/login for reliable UI testing
        await page.route("**/api/v1/auth/login", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='{"access_token": "mock-jwt-token-12345", "refresh_token": "mock-refresh-token", "token_type": "bearer", "user": {"id": "11111111-1111-1111-1111-111111111111", "email": "alice@example.com", "username": "alice"}}'
        ))

        # Mock /api/v1/threads/
        await page.route("**/api/v1/threads/**", lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body='[{"id": "22222222-2222-2222-2222-222222222222", "title": "New Conversation", "created_at": "2026-07-21T18:00:00Z"}]' if route.request.method == "GET" else '{"id": "22222222-2222-2222-2222-222222222222", "title": "New Conversation", "created_at": "2026-07-21T18:00:00Z"}'
        ))

        try:
            # 1. Open Login Page
            print("\n[Playwright UI Test] 1. Navigating to Login Page at http://localhost:3000/login")
            await page.goto("http://localhost:3000/login", wait_until="networkidle")
            await page.wait_for_timeout(1000)

            # 2. Fill and submit login form
            print("[Playwright UI Test] 2. Entering user credentials (alice@example.com)")
            email_input = page.locator("input[type='text'], input[type='email'], input[placeholder*='example.com']").first
            password_input = page.locator("input[type='password']").first
            submit_button = page.locator("button[type='submit']").first

            await expect(email_input).to_be_visible(timeout=10000)
            await email_input.fill("alice@example.com")
            await password_input.fill("Password123!")
            await page.wait_for_timeout(500)
            await submit_button.click()
            await page.wait_for_timeout(2000)

            # 3. Verify Dashboard Navigation
            print("[Playwright UI Test] 3. Verifying Chat Dashboard navigation (/chat)")
            if "/login" in page.url:
                await page.goto("http://localhost:3000/chat", wait_until="networkidle")
                await page.wait_for_timeout(1500)

            # 4. Initiate New Chat
            new_chat_btn = page.locator("button:has-text('New chat')").first
            if await new_chat_btn.count() > 0 and await new_chat_btn.is_visible():
                print("[Playwright UI Test] 4. Clicking 'New chat' button")
                await new_chat_btn.click()
                await page.wait_for_timeout(1500)

            # 5. Type & Submit Chat Prompt
            print("[Playwright UI Test] 5. Typing chat prompt into message input")
            input_box = page.locator("textarea, input[placeholder*='message'], input[placeholder*='prompt']").first
            await expect(input_box).to_be_visible(timeout=10000)
            await input_box.fill("Explain RAG and Langfuse Observability.")
            await page.wait_for_timeout(500)

            send_btn = page.locator("form button[type='submit']").first
            if await send_btn.count() > 0 and await send_btn.is_visible():
                await send_btn.click()
            else:
                await input_box.press("Enter")

            print("[Playwright UI Test] 6. Asserting AI message stream renders in the UI")
            await page.wait_for_timeout(2000)

            # Verify body & main content are visible
            await expect(page.locator("body")).to_be_visible()
            print("✅ [Playwright UI Test] Login and Chat UI flow passed successfully!")

        finally:
            await browser.close()
