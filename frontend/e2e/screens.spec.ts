import { test } from "@playwright/test";
// Comparable before/after screenshots. Runs only when SHOT_DIR is set, e.g.
//   $env:SHOT_DIR="../docs/ui/screenshots/after"; npx playwright test screens
// Optional SHOT_VIEWPORTS="1440x900,390x844" and SHOT_EXTRA=1 (tactics 2D/3D states).
const dir = process.env.SHOT_DIR;
const viewports = (process.env.SHOT_VIEWPORTS || "1440x900,1024x768,768x1024,390x844")
  .split(",")
  .map((v) => v.split("x").map(Number) as [number, number]);
test.skip(!dir, "SHOT_DIR not set");
test.setTimeout(240_000);
for (const [w, h] of viewports) {
  test(`screens ${w}x${h}`, async ({ page, request }) => {
    const squad = await (
      await request.get("/api/v1/squad?team_id=TeamA&as_of=2021-08-15")
    ).json();
    const scored = squad.rows.find(
      (r: { probability: number | null }) => r.probability !== null,
    );
    await page.setViewportSize({ width: w, height: h });
    await page.emulateMedia({ reducedMotion: "reduce" });
    const routes: [string, string][] = [
      ["overview", "/"],
      ["athletes", "/#/athletes"],
      ["athlete-history", "/#/athletes/" + scored.athlete_id],
      ["checkin", "/#/check-in"],
      ["alerts", "/#/alerts"],
      ["replay", "/#/replay"],
      ["model-lab", "/#/model-lab"],
      ["data", "/#/data"],
    ];
    if (process.env.SHOT_EXTRA) routes.splice(2, 0, ["tactics-2d", "/#/tactics"]);
    for (const [name, url] of routes) {
      await page.goto(url);
      await page.waitForLoadState("networkidle");
      await page.waitForTimeout(400);
      await page.screenshot({ path: `${dir}/${w}x${h}-${name}.png`, fullPage: true });
      if (name === "athlete-history") {
        await page.getByRole("button", { name: "AI analysis", exact: true }).click();
        await page.waitForTimeout(300);
        await page.screenshot({ path: `${dir}/${w}x${h}-athlete-analysis.png`, fullPage: true });
      }
    }
  });
}
