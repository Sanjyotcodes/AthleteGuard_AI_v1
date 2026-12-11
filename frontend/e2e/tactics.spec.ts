import { test, expect } from "@playwright/test";
import type { Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Tactics board + redesign acceptance flows against the real local API (Team A, 2021-08-15).
const shots = process.env.SHOT_DIR;

function watch(page: Page) {
  const errors: string[] = [];
  const outcomeRequests: string[] = [];
  page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push("console: " + m.text());
  });
  page.on("request", (r) => {
    if (r.url().includes("/replay/outcome")) outcomeRequests.push(r.url());
  });
  return { errors, outcomeRequests };
}
// Pitch slot buttons: accessible names start with the slot code ("GK (Goalkeeper): empty slot…" / "GK: Player A01, Watch").
const slot = (page: Page, id: string) => page.getByRole("button", { name: new RegExp(`^${id}[ :(]`) }).first();
const xiRow = (page: Page, id: string) => page.locator(".xi-table tbody tr").filter({ has: page.locator(`.token-role:text-is("${id}")`) });
const count = (page: Page) => page.locator(".xi-count b").first();

async function openTactics(page: Page, reduced = true) {
  await page.emulateMedia({ reducedMotion: reduced ? "reduce" : "no-preference" });
  await page.goto("/#/tactics");
  await expect(page.getByRole("heading", { name: "Proposed XI · staff draft" })).toBeVisible();
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    // Fresh drafts per test (but keep storage functional).
    if (!sessionStorage.getItem("ag-test-init")) {
      try {
        Object.keys(localStorage)
          .filter((k) => k.startsWith("athleteguard."))
          .forEach((k) => localStorage.removeItem(k));
      } catch {}
      sessionStorage.setItem("ag-test-init", "1");
    }
  });
});

test("full staff flow: overview → profile → AI → tactics → bench → compare → swap → undo → formation → scope switch → saved draft", async ({ page }) => {
  const w = watch(page);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Squad overview", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Tactics board" })).toBeVisible();
  // overview → selected player → profile → AI explanation
  await page.locator(".table-wrap tbody .athlete-link").first().click();
  await expect(page.getByRole("heading", { name: "Personal readiness history" })).toBeVisible();
  await page.getByRole("button", { name: "AI analysis", exact: true }).click();
  await expect(page.getByRole("heading", { name: /What is being estimated\?/ })).toBeVisible();
  await expect(page.getByRole("heading", { name: /What influenced the model\?/ })).toBeVisible();
  await expect(page.getByText(/log-odds/).first()).toBeVisible();
  await expect(page.getByText("0 = no contribution")).toBeVisible();
  await page.getByRole("button", { name: /Show all \d+ contributions/ }).click();
  await expect(page.locator(".shap-row")).toHaveCount(61);

  // tactics: eleven empty slots, no auto-fill
  await page.getByRole("link", { name: "Tactics board" }).click();
  await expect(page.getByRole("heading", { name: "Proposed XI · staff draft" })).toBeVisible();
  await expect(count(page)).toHaveText("0");
  await expect(page.locator(".xi-table tbody tr")).toHaveCount(11);
  await expect(page.getByText("Unassigned")).toHaveCount(11);

  // click player → choose slot (no drag)
  const pool = page.locator(".pool-grid .player-card");
  const firstName = (await pool.nth(0).locator("strong").textContent())!.trim();
  await pool.nth(0).click();
  await expect(page.locator(".placing-banner")).toContainText("Placing");
  await slot(page, "GK").click();
  await expect(xiRow(page, "GK")).toContainText(new RegExp(firstName, "i"));
  await expect(count(page)).toHaveText("1");
  // pitch + XI list + drawer updated together
  await expect(page.locator(".tactics-drawer")).toContainText("3-day readiness decline");
  await expect(page.locator(".tactics-drawer")).toContainText(/Planned slot GK/);

  // second player via the slot menu (keyboard-equivalent path)
  const second = (await pool.nth(0).locator("strong").textContent())!.trim();
  await pool.nth(0).click();
  await page.getByLabel("Assign to slot").selectOption({ label: "RCM · Central midfield (empty)" });
  await expect(xiRow(page, "RCM")).toContainText(new RegExp(second, "i"));

  // bench two players
  const b1 = (await pool.nth(0).locator("strong").textContent())!.trim();
  await pool.nth(0).click();
  await page.locator(".tactics-drawer").getByRole("button", { name: "Move to bench" }).click();
  const b2 = (await pool.nth(0).locator("strong").textContent())!.trim();
  await pool.nth(0).click();
  await page.locator(".tactics-drawer").getByRole("button", { name: "Move to bench" }).click();
  await expect(page.locator(".bench .sheet-card")).toHaveCount(2);

  // staff role entry → role filter in bench alternatives
  await page.locator(".bench .sheet-main").nth(1).click();
  await page.locator(".tactics-drawer .role-chip", { hasText: "GK" }).click();
  // Selecting a bench player enters placing mode: tapping the occupied GK slot is a bench → slot substitution.
  await slot(page, "GK").click();
  await expect(xiRow(page, "GK")).toContainText(new RegExp(b2, "i"));
  await expect(page.locator(".bench")).toContainText(new RegExp(firstName, "i"));
  // undo restores
  await page.getByRole("button", { name: "Undo" }).click();
  await expect(xiRow(page, "GK")).toContainText(new RegExp(firstName, "i"));

  // occupied slot → bench alternatives with role filter → compare → swap in
  await page.keyboard.press("Escape");
  await slot(page, "GK").click();
  await expect(page.getByRole("heading", { name: "Bench alternatives for GK" })).toBeVisible();
  await expect(page.locator(".alternatives")).toContainText("position data not supplied");
  await page.locator(".alternatives").getByLabel(/Only staff-marked GK/).check();
  await expect(page.locator(".alternatives .candidate-list li")).toHaveCount(1);
  await page.locator(".alternatives").getByRole("button", { name: "Compare" }).click();
  await expect(page.getByRole("heading", { name: /Side-by-side comparison/ })).toBeVisible();
  await expect(page.locator(".compare-table")).toContainText("Monitoring status");
  await expect(page.locator(".compare-panel")).toContainText("does not mean safe to play");
  await page.locator(".alternatives").getByRole("button", { name: "Swap in" }).click();
  await expect(xiRow(page, "GK")).toContainText(new RegExp(b2, "i"));
  await page.getByRole("button", { name: "Undo" }).click();
  await expect(xiRow(page, "GK")).toContainText(new RegExp(firstName, "i"));
  if (shots) await page.screenshot({ path: `${shots}/1440x900-tactics-2d-draft.png`, fullPage: true });

  // formation change: RCM does not exist in 4-2-3-1 → explicit reconcile
  await page.getByLabel("Formation").selectOption("4-2-3-1");
  await expect(page.getByRole("heading", { name: "Resolve after formation change" })).toBeVisible();
  await expect(page.locator(".reconcile")).toContainText(new RegExp(second, "i"));
  await expect(xiRow(page, "GK")).toContainText(new RegExp(firstName, "i"));
  await page.locator(".reconcile").getByLabel("Assign to slot").selectOption({ index: 6 });
  await expect(page.getByRole("heading", { name: "Resolve after formation change" })).toHaveCount(0);
  const planned = await count(page).textContent();
  expect(planned).toBe("2");

  // team/date switch → clean scoped draft; return → saved draft
  await page.getByLabel("Morning cutoff").fill("2021-08-16");
  await expect(count(page)).toHaveText("0");
  await expect(page.locator(".bench .sheet-card")).toHaveCount(0);
  await page.getByLabel("Select team").selectOption("TeamB");
  await expect(count(page)).toHaveText("0");
  await page.getByLabel("Select team").selectOption("TeamA");
  await page.getByLabel("Morning cutoff").fill("2021-08-15");
  await expect(count(page)).toHaveText("2");
  await expect(page.getByLabel("Formation")).toHaveValue("4-2-3-1");
  await expect(page.locator(".bench .sheet-card")).toHaveCount(2);
  // storage holds references only
  const stored = await page.evaluate(() =>
    Object.entries(localStorage).filter(([k]) => k.startsWith("athleteguard.lineup")).map(([, v]) => v).join("\n"),
  );
  expect(stored).toContain("TeamA-");
  expect(stored).not.toMatch(/probability|status|outcome|readiness/);

  // reset with in-app confirmation, then undo
  await page.getByRole("button", { name: "Reset draft" }).click();
  await expect(page.getByRole("dialog", { name: "Reset this draft?" })).toBeVisible();
  await page.getByRole("dialog").getByRole("button", { name: "Keep draft" }).click();
  await expect(count(page)).toHaveText("2");
  await page.getByRole("button", { name: "Reset draft" }).click();
  await page.getByRole("dialog").getByRole("button", { name: "Reset draft" }).click();
  await expect(count(page)).toHaveText("0");
  await page.getByRole("button", { name: "Undo" }).click();
  await expect(count(page)).toHaveText("2");

  // profile link from drawer
  await slot(page, "GK").click();
  await page.locator(".tactics-drawer").getByRole("button", { name: "Open profile" }).click();
  await expect(page.getByRole("heading", { name: "Personal readiness history" })).toBeVisible();

  expect(w.outcomeRequests, "lineup UI must never request future outcomes").toEqual([]);
  expect(w.errors).toEqual([]);
});

test("keyboard-only assignment, swap and undo", async ({ page }) => {
  const w = watch(page);
  await openTactics(page);
  const card = page.locator(".pool-grid .player-card").first();
  const name = (await card.locator("strong").textContent())!.trim();
  await card.focus();
  await page.keyboard.press("Enter");
  await slot(page, "ST").focus();
  await page.keyboard.press("Enter");
  await expect(xiRow(page, "ST")).toContainText(new RegExp(name, "i"));
  const next = page.locator(".pool-grid .player-card").first();
  const name2 = (await next.locator("strong").textContent())!.trim();
  await next.focus();
  await page.keyboard.press("Space");
  // keyboard via the XI list "Place here" button
  const place = xiRow(page, "GK").getByRole("button");
  await place.focus();
  await page.keyboard.press("Enter");
  await expect(xiRow(page, "GK")).toContainText(new RegExp(name2, "i"));
  // swap ST ↔ GK through the move menu using keyboard selection
  const menu = page.locator(".tactics-drawer").getByLabel("Move / swap to slot");
  await menu.focus();
  await menu.selectOption({ index: 9 }); // keyboard-operable native select
  await page.getByRole("button", { name: "Undo" }).focus();
  await page.keyboard.press("Enter");
  await expect(xiRow(page, "GK")).toContainText(new RegExp(name2, "i"));
  await page.keyboard.press("Escape");
  expect(w.errors).toEqual([]);
});

test("touch-only assignment on a phone viewport, no page overflow", async ({ browser }) => {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, reducedMotion: "reduce" });
  const page = await ctx.newPage();
  const w = watch(page);
  await page.goto("/#/tactics");
  await expect(page.getByRole("heading", { name: "Proposed XI · staff draft" })).toBeVisible();
  await expect(page.locator(".pitch-2d.vertical")).toBeVisible();
  const card = page.locator(".pool-grid .player-card").first();
  const name = (await card.locator("strong").textContent())!.trim();
  await card.tap();
  await slot(page, "LB").tap();
  await expect(xiRow(page, "LB")).toContainText(new RegExp(name, "i"));
  const box = await slot(page, "GK").boundingBox();
  expect(box!.width).toBeGreaterThanOrEqual(44);
  expect(box!.height).toBeGreaterThanOrEqual(44);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBeTruthy();
  if (shots) await page.screenshot({ path: `${shots}/390x844-tactics-touch.png`, fullPage: true });
  expect(w.errors).toEqual([]);
  await ctx.close();
});

test("3D view: lazy renderer, labels, token selection, camera controls, context loss → 2D", async ({ page }) => {
  const w = watch(page);
  await page.addInitScript(() => localStorage.setItem("athleteguard.pitchView", "3d"));
  await openTactics(page, false);
  await expect(page.getByRole("button", { name: "3D" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".pitch-3d canvas")).toBeVisible({ timeout: 30_000 });
  // place one player so a pawn exists
  const card = page.locator(".pool-grid .player-card").first();
  const name = (await card.locator("strong").textContent())!.trim();
  await card.click();
  await page.locator('.label-3d[data-slot3d="ST"]').click();
  await expect(xiRow(page, "ST")).toContainText(new RegExp(name, "i"));
  await expect(page.locator('.label-3d[data-slot3d="ST"]')).toHaveClass(/selected/);
  await expect(page.locator('.label-3d[data-slot3d="ST"]')).toBeVisible();
  for (const label of ["Zoom in", "Rotate left", "Tilt view", "Focus selected slot", "Reset camera"])
    await page.getByRole("button", { name: label }).click();
  await page.waitForTimeout(600);
  if (shots) await page.screenshot({ path: `${shots}/1440x900-tactics-3d.png`, fullPage: false });
  // formation change re-flows 3D tokens too
  await page.getByLabel("Formation").selectOption("3-5-2");
  await expect(page.locator(".label-3d")).toHaveCount(11);
  await expect(page.locator('.label-3d[data-slot3d="LST"]')).toHaveCount(1);
  // simulated GPU context loss
  await page.evaluate(() => {
    const c = document.querySelector(".pitch-3d canvas") as HTMLCanvasElement;
    const gl = (c.getContext("webgl2") || c.getContext("webgl")) as WebGLRenderingContext;
    gl.getExtension("WEBGL_lose_context")!.loseContext();
  });
  await expect(page.getByText(/graphics context was lost/)).toBeVisible();
  await expect(page.locator(".pitch-2d")).toBeVisible();
  // 3-5-2 has no "ST" slot (RST/LST), so the player awaits an explicit staff decision — draft intact.
  await expect(page.locator(".reconcile")).toContainText(new RegExp(name, "i"));
  expect(w.errors.filter((e) => !/CONTEXT_LOST|context lost/i.test(e))).toEqual([]);
});

test("WebGL unavailable: 2D works, 3D disabled with reason; charts still render", async ({ page }) => {
  const w = watch(page);
  await page.addInitScript(() => {
    const orig = HTMLCanvasElement.prototype.getContext;
    // @ts-expect-error test override
    HTMLCanvasElement.prototype.getContext = function (type: string, ...rest: unknown[]) {
      if (/webgl/i.test(type)) return null;
      // @ts-expect-error passthrough
      return orig.call(this, type, ...rest);
    };
  });
  await openTactics(page, false);
  await expect(page.getByText(/WebGL could not start/)).toBeVisible();
  await expect(page.getByRole("button", { name: "3D" })).toBeDisabled();
  await page.locator(".pool-grid .player-card").first().click();
  await slot(page, "CM").click();
  await expect(count(page)).toHaveText("1");
  await page.goto("/#/model-lab");
  await expect(page.getByRole("heading", { name: "Probability calibration" })).toBeVisible();
  await expect(page.locator(".recharts-surface").first()).toBeVisible();
  expect(w.errors).toEqual([]);
});

test("browser storage denied: board works, says it won't persist", async ({ page }) => {
  const w = watch(page);
  await page.addInitScript(() => {
    Object.defineProperty(window, "localStorage", {
      configurable: true,
      get() {
        throw new DOMException("denied", "SecurityError");
      },
    });
  });
  await openTactics(page);
  await expect(page.getByText("Unsaved · storage unavailable")).toBeVisible();
  await expect(page.getByText(/Browser storage is unavailable/)).toBeVisible();
  await page.locator(".pool-grid .player-card").first().click();
  await slot(page, "GK").click();
  await expect(count(page)).toHaveText("1");
  expect(w.errors).toEqual([]);
});

test("corrupt saved draft recovers with a notice", async ({ page }) => {
  await page.addInitScript(() => {
    try {
      localStorage.setItem("athleteguard.lineup.v1|TeamA|2021-08-15|historical_replay", "{oops");
    } catch {}
  });
  await openTactics(page);
  await expect(page.getByText(/was unreadable/)).toBeVisible();
  await expect(count(page)).toHaveText("0");
});

test("original functions after refactor: CSV export, search/filter/sort, cohort + curve switches, dataset tabs", async ({ page }) => {
  const w = watch(page);
  await page.goto("/#/athletes");
  await expect(page.getByRole("heading", { name: "Squad roster" })).toBeVisible();
  const rows = page.locator(".table-wrap tbody tr");
  const total = await rows.count();
  expect(total).toBe(25);
  const [download] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Export CSV" }).click()]);
  const csv = await (await download.createReadStream()).toArray();
  const text = Buffer.concat(csv).toString();
  expect(text.split("\n")[0]).toBe("athlete_id,as_of,mode,status,probability,reporting_adherence");
  expect(text.split("\n").length).toBe(26);
  await page.getByLabel("Search athlete ID or alias").fill("A14");
  await expect(rows).toHaveCount(1);
  await page.getByLabel("Search athlete ID or alias").fill("");
  await page.getByLabel("Filter roster status").selectOption("INSUFFICIENT_DATA");
  await expect(rows).toHaveCount(5);
  await page.getByLabel("Filter roster status").selectOption("all");
  await page.getByLabel("Sort roster").selectOption("readiness");
  await expect(rows.first()).toContainText("3.0");
  await page.goto("/#/model-lab");
  await expect(page.getByRole("heading", { name: /Measured vs research targets/ })).toBeVisible();
  await expect(page.locator(".verdict.not-met").first()).toBeVisible();
  for (const c of ["TeamB 2020", "TeamB 2021", "TeamB combined", "TeamA 2021"]) {
    await page.getByLabel("Held-out cohort").selectOption(c);
    await expect(page.locator(".stat").first()).not.toContainText("—");
  }
  await page.getByLabel("Metric curve").selectOption("pr");
  await expect(page.getByRole("heading", { name: "Precision–recall curve" })).toBeVisible();
  await page.getByLabel("Metric curve").selectOption("roc");
  await expect(page.getByRole("heading", { name: "ROC curve" })).toBeVisible();
  await page.goto("/#/data");
  await page.getByRole("button", { name: "Data dictionary" }).click();
  await expect(page.getByRole("heading", { name: "Verified fields and source semantics" })).toBeVisible();
  await page.getByRole("button", { name: "Endpoint & validation protocol" }).click();
  await expect(page.getByRole("heading", { name: "Frozen prospective endpoint and split protocol" })).toBeVisible();
  expect(w.errors).toEqual([]);
});

for (const [vw, vh] of [
  [1440, 900],
  [1024, 768],
  [768, 1024],
  [390, 844],
]) {
  test(`no page-level horizontal overflow at ${vw}x${vh}`, async ({ page, request }) => {
    const squad = await (await request.get("/api/v1/squad?team_id=TeamA&as_of=2021-08-15")).json();
    const id = squad.rows.find((r: { probability: number | null }) => r.probability !== null).athlete_id;
    await page.setViewportSize({ width: vw, height: vh });
    await page.emulateMedia({ reducedMotion: "reduce" });
    for (const r of ["/", "/#/athletes", "/#/tactics", "/#/check-in", "/#/alerts", "/#/replay", "/#/model-lab", "/#/data", `/#/athletes/${id}`]) {
      await page.goto(r);
      await page.waitForLoadState("networkidle");
      const ok = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);
      expect(ok, `${r} overflows at ${vw}px`).toBeTruthy();
    }
  });
}

test("axe scan: no serious/critical violations on core pages", async ({ page, request }) => {
  const squad = await (await request.get("/api/v1/squad?team_id=TeamA&as_of=2021-08-15")).json();
  const id = squad.rows.find((r: { probability: number | null }) => r.probability !== null).athlete_id;
  await page.emulateMedia({ reducedMotion: "reduce" });
  const report: Record<string, { id: string; impact: string | null | undefined; nodes: number }[]> = {};
  for (const [name, url, click] of [
    ["overview", "/", ""],
    ["tactics", "/#/tactics", ""],
    ["athlete-analysis", `/#/athletes/${id}`, "AI analysis"],
    ["model-lab", "/#/model-lab", ""],
    ["data", "/#/data", ""],
    ["alerts", "/#/alerts", ""],
    ["check-in", "/#/check-in", ""],
    ["replay", "/#/replay", ""],
  ]) {
    await page.goto(url);
    await page.waitForLoadState("networkidle");
    if (click) await page.getByRole("button", { name: click, exact: true }).click();
    const res = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    report[name] = res.violations.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.length }));
  }
  console.log("AXE " + JSON.stringify(report));
  const serious = Object.entries(report).flatMap(([p, vs]) => vs.filter((v) => v.impact === "serious" || v.impact === "critical").map((v) => `${p}:${v.id}(${v.nodes})`));
  expect(serious).toEqual([]);
});
