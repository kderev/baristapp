"""End-to-end & visual Playwright verification against the live BaristApp Docker container.

Verifies the full user journey (Phases 1–4) on both Desktop (1440x900) and Mobile iPhone 15 Pro (393x852),
captures screenshots for visual inspection, and verifies zero console/page errors or horizontal overflow.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from playwright.sync_api import Page, expect, sync_playwright

BASE_URL = os.environ.get("BARISTAPP_E2E_URL", "http://127.0.0.1:8096")
SCREENSHOT_DIR = Path(os.environ.get("BARISTAPP_SCREENSHOT_DIR", "/tmp/baristapp_screenshots"))


def assert_no_horizontal_overflow(page: Page, label: str) -> None:
    overflow = page.evaluate(
        "() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2"
    )
    assert not overflow, f"Horizontal overflow detected on {label}"


def run_e2e() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    console_errors: list[str] = []

    with sync_playwright() as p:
        version = p.request.new_context().get(f"{BASE_URL}/api/v1/health").json()["version"]
        browser = p.chromium.launch()

        # --- 1. Desktop (1440x900) Full Flow ---
        desktop_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, locale="fr-FR")
        page = desktop_ctx.new_page()
        page.on("pageerror", lambda err: console_errors.append(f"pageerror: {err}"))
        page.on(
            "console",
            lambda msg: console_errors.append(f"console.error: {msg.text}")
            if msg.type == "error"
            else None,
        )

        # Open app -> First-run Bootstrap screen
        page.goto(BASE_URL, wait_until="networkidle")
        expect(page.get_by_role("heading", name="Créer votre compte BaristApp")).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-bootstrap")
        page.screenshot(path=str(SCREENSHOT_DIR / "01_desktop_bootstrap.png"))

        page.fill("#auth-name", "Kevin")
        page.fill("#auth-email", "kevin@baristapp.dev")
        page.fill("#auth-password", "EspressoSpecialite2026!")
        page.get_by_role("button", name="Créer mon compte").click()

        # Onboarding Step 1 -> 4
        expect(page.get_by_role("heading", name="Bienvenue sur BaristApp")).to_be_visible()
        page.get_by_role("button", name="Continuer").click()

        # Step 2: Equipment
        expect(page.get_by_role("heading", name="Votre matériel")).to_be_visible()
        page.get_by_placeholder("Ex. De'Longhi, Sage, Profitec...").fill("De'Longhi")
        page.get_by_placeholder("Ex. La Specialista Arte EC9155").fill("La Specialista Arte EC9155")
        page.get_by_placeholder("51, 54 ou 58").fill("51")
        page.get_by_placeholder("Ex. Kingrinder, DF, Baratza...").fill("Kingrinder")
        page.get_by_placeholder("Ex. K2, DF54, Niche Zero").fill("K2")
        page.get_by_role("button", name="Continuer").click()

        # Step 3: Taste preferences
        expect(page.get_by_role("heading", name="Vos préférences gustatives")).to_be_visible()
        page.get_by_role("button", name="Agrumes").click()
        page.get_by_role("button", name="Continuer").click()

        # Step 4: Summary -> Finish
        expect(page.get_by_role("heading", name="Votre espace barista est prêt")).to_be_visible()
        page.get_by_role("button", name="Terminer").click()

        # Today Dashboard (Empty state -> strictly honest, zero fake recs)
        expect(page.get_by_text("Prêt pour votre première extraction ?")).to_be_visible()
        expect(page.get_by_text(f"BaristApp v{version}")).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-today-empty")
        page.screenshot(path=str(SCREENSHOT_DIR / "02_desktop_today_empty.png"))

        # Verify What's New editorial modal opens on demand from sidebar version badge
        page.get_by_role("button", name=f"BaristApp v{version}").click()
        expect(page.get_by_role("dialog")).to_be_visible()
        expect(page.get_by_role("dialog").get_by_text(re.compile(r"^\d{1,2} [a-zéû]+ \d{4}$")).first).to_be_visible()
        page.screenshot(path=str(SCREENSHOT_DIR / "02b_desktop_whats_new.png"))
        page.get_by_role("button", name="C'est parti").click()
        expect(page.get_by_role("dialog")).not_to_be_visible()

        # Add a Coffee with initial bag
        page.get_by_role("link", name="Mes cafés").click()
        expect(page.get_by_role("heading", name="Mes cafés")).to_be_visible()
        page.get_by_role("button", name="Ajouter un café").first.click()
        page.get_by_placeholder("Ex. Éthiopie Yirgacheffe").fill("Éthiopie Yirgacheffe Worka")
        page.get_by_placeholder("Ex. Lomi, Kawa...").fill("Torréfacteur Local")
        page.get_by_label("Pays d'origine").fill("Éthiopie")
        page.get_by_placeholder("Bergamote, Citron, Jasmin").fill("Bergamote, Citron, Jasmin")
        page.get_by_placeholder("15.50").fill("14.50")
        page.get_by_role("button", name="Enregistrer").click()
        expect(page.get_by_text("Éthiopie Yirgacheffe Worka")).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-coffees")
        page.screenshot(path=str(SCREENSHOT_DIR / "03_desktop_coffees.png"))

        # Log an Extraction with live stopwatch + tasting + aroma wheel
        page.get_by_role("link", name="Nouvelle extraction").click()
        expect(page.get_by_role("heading", name="Nouvelle extraction")).to_be_visible()

        page.get_by_text("Chronomètre", exact=True).first.click()
        # Start and stop stopwatch briefly
        page.get_by_role("button", name="Démarrer").click()
        page.wait_for_timeout(400)
        page.get_by_role("button", name="Arrêter").click()

        # Select coffee and enter brew telemetry
        page.locator("select").nth(1).select_option(index=1)
        page.locator("summary").filter(has_text="Recette et réglages").click()
        page.get_by_placeholder("18.0").fill("18")
        page.get_by_placeholder("36.0").fill("36")
        page.get_by_placeholder("27.0").fill("27")
        page.get_by_placeholder("Ex. 42").fill("42")
        expect(page.get_by_test_id("live-ratio")).to_have_text("1:2")

        # Tasting: select aroma descriptor & rating
        page.get_by_text("Goût, arômes et commentaire").click()
        page.get_by_role("button", name="Bergamote").click()
        page.locator('input[type="range"]').fill("8.5")
        assert_no_horizontal_overflow(page, "desktop-extract")
        page.screenshot(path=str(SCREENSHOT_DIR / "04_desktop_extract.png"), full_page=True)

        page.get_by_role("button", name="Enregistrer l'extraction").click()

        # Populated Today Dashboard
        expect(page.get_by_text("Éthiopie Yirgacheffe Worka").first).to_be_visible()
        expect(page.get_by_text("232 g estimés restants")).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-today-populated")
        page.screenshot(path=str(SCREENSHOT_DIR / "05_desktop_today_populated.png"), full_page=True)

        # Equipment page & grinder history
        page.get_by_role("link", name="Matériel").click()
        expect(page.get_by_text("De'Longhi La Specialista Arte EC9155")).to_be_visible()
        page.get_by_role("button", name="Moulins").click()
        expect(page.get_by_text("Kingrinder K2")).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-equipment")

        # Phase 2A: Dial-in page
        page.get_by_role("link", name="Dial-in").click()
        expect(page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-dialin")

        # Phase 2B: Coach Barista (100% functional without any AI key)
        page.get_by_role("link", name="Coach Barista").click()
        expect(page.locator("h1").first).to_be_visible()
        coach_input = page.get_by_role("textbox").first
        coach_input.fill("Comment améliorer mon dernier espresso ?")
        page.locator("form button[type='submit']").first.click()
        expect(page.get_by_text("deterministic").first).to_be_visible(timeout=10000)
        assert_no_horizontal_overflow(page, "desktop-coach")
        page.screenshot(path=str(SCREENSHOT_DIR / "10_desktop_coach.png"))

        # Phase 3: Statistics (lazy-loaded Recharts chunk)
        page.get_by_role("link", name="Statistiques").click()
        expect(page.locator("h1").first).to_be_visible()
        page.wait_for_timeout(400)
        assert_no_horizontal_overflow(page, "desktop-stats")
        page.screenshot(path=str(SCREENSHOT_DIR / "11_desktop_stats.png"), full_page=True)

        # Phase 3: Recipes
        page.get_by_role("link", name="Recettes").click()
        expect(page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-recipes")

        # Phase 3: Barista Academy
        page.get_by_role("link", name=re.compile("Academy")).click()
        expect(page.get_by_role("heading", name=re.compile("Academy"))).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-academy")

        # Phase 3: Discovery
        page.get_by_role("link", name="Découverte").click()
        expect(page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-discovery")

        # Phase 3: Maintenance
        page.get_by_role("link", name="Entretien").click()
        expect(page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-maintenance")

        # Phase 4: Integrations & Portability
        page.get_by_role("link", name="Intégrations").click()
        expect(page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(page, "desktop-integrations")
        page.screenshot(path=str(SCREENSHOT_DIR / "12_desktop_integrations.png"), full_page=True)

        # --- 2. Mobile iPhone 15 Pro (393x852) Visual & Functional Check ---
        mobile_ctx = browser.new_context(
            viewport={"width": 393, "height": 852},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
            locale="fr-FR",
        )
        m_page = mobile_ctx.new_page()
        m_page.on("pageerror", lambda err: console_errors.append(f"mobile pageerror: {err}"))

        m_page.goto(BASE_URL, wait_until="networkidle")
        m_page.fill("#auth-email", "kevin@baristapp.dev")
        m_page.fill("#auth-password", "EspressoSpecialite2026!")
        m_page.get_by_role("button", name="Se connecter").click()

        expect(m_page.get_by_text("Éthiopie Yirgacheffe Worka").first).to_be_visible()
        assert_no_horizontal_overflow(m_page, "mobile-today-light")
        m_page.screenshot(path=str(SCREENSHOT_DIR / "06_mobile_today_light.png"), full_page=True)

        # Coach is in the full navigation drawer on mobile.
        m_page.get_by_role("button", name="Ouvrir le menu").click()
        m_page.get_by_role("dialog").get_by_role("link", name="Coach").click()
        expect(m_page.locator("h1").first).to_be_visible()
        assert_no_horizontal_overflow(m_page, "mobile-coach-light")

        # Switch to Dark mode in Settings to verify both themes & mobile hub
        m_page.get_by_role("link", name="Profil").click()
        expect(m_page.get_by_role("heading", name="Profil & Paramètres")).to_be_visible()
        expect(m_page.get_by_text(f"À propos de BaristApp v{version}")).to_be_visible()
        m_page.get_by_role("button", name="Sombre").click()
        m_page.wait_for_timeout(200)
        assert_no_horizontal_overflow(m_page, "mobile-settings-dark")
        m_page.screenshot(path=str(SCREENSHOT_DIR / "07_mobile_settings_dark.png"))

        # Verify What's New editorial sheet on iPhone in dark mode
        m_page.get_by_role("button", name=f"Nouveautés v{version}").click()
        expect(m_page.get_by_role("dialog")).to_be_visible()
        m_page.screenshot(path=str(SCREENSHOT_DIR / "07b_mobile_whats_new_dark.png"))
        m_page.get_by_role("button", name="C'est parti").click()
        expect(m_page.get_by_role("dialog")).not_to_be_visible()

        # Check Mobile Today in Dark Mode
        m_page.get_by_role("link", name="Aujourd'hui").click()
        expect(m_page.get_by_text("Éthiopie Yirgacheffe Worka").first).to_be_visible()
        assert_no_horizontal_overflow(m_page, "mobile-today-dark")
        m_page.screenshot(path=str(SCREENSHOT_DIR / "08_mobile_today_dark.png"))

        # Check Mobile Extract + Stopwatch in Dark Mode
        m_page.get_by_role("link", name="Extraire").click()
        expect(m_page.get_by_role("heading", name="Nouvelle extraction")).to_be_visible()
        assert_no_horizontal_overflow(m_page, "mobile-extract-dark")
        m_page.screenshot(path=str(SCREENSHOT_DIR / "09_mobile_extract_dark.png"))

        # Check Mobile Stats in Dark Mode via direct navigation
        m_page.goto(f"{BASE_URL}/stats", wait_until="networkidle")
        expect(m_page.locator("h1").first).to_be_visible()
        m_page.wait_for_timeout(300)
        assert_no_horizontal_overflow(m_page, "mobile-stats-dark")
        m_page.screenshot(path=str(SCREENSHOT_DIR / "13_mobile_stats_dark.png"))

        # Reload a previously authenticated PWA offline, then replay exactly once.
        m_page.evaluate("navigator.serviceWorker.ready")
        mobile_ctx.set_offline(True)
        m_page.reload(wait_until="domcontentloaded")
        expect(m_page.get_by_text(re.compile("Mode hors connexion"))).to_be_visible()
        expect(m_page.get_by_role("button", name="Démarrer")).to_be_visible()
        m_page.get_by_placeholder("18.0").fill("17")
        m_page.get_by_role("button", name="Enregistrer l'extraction").click()
        expect(m_page.get_by_text(re.compile("1 extraction.*non synchronisée"))).to_be_visible()
        m_page.reload(wait_until="domcontentloaded")
        expect(m_page.get_by_text(re.compile("1 extraction.*non synchronisée"))).to_be_visible()
        m_page.get_by_placeholder("18.0").fill("16")
        with m_page.expect_response(
            lambda response: response.url.endswith("/api/v1/extractions") and response.request.method == "POST"
        ) as replay:
            mobile_ctx.set_offline(False)
        assert replay.value.status == 201
        expect(m_page.get_by_placeholder("18.0")).to_have_value("16")
        submitted = replay.value.request.post_data_json
        assert submitted["dose_g"] == 17 and submitted["client_id"] and submitted["extracted_at"]
        expect(m_page.get_by_text(re.compile("non synchronisée"))).to_have_count(0)
        shots = mobile_ctx.request.get(f"{BASE_URL}/api/v1/extractions").json()
        assert len(shots) == 2

        browser.close()

    assert not console_errors, f"Browser console/page errors detected: {console_errors}"
    print(f"[baristapp-e2e] All Desktop & iPhone 15 Pro checks passed! Screenshots in {SCREENSHOT_DIR}")


if __name__ == "__main__":
    run_e2e()
