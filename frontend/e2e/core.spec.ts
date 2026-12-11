import { test, expect } from "@playwright/test";
test("real core workflow, sandbox isolation and explicit outcome reveal", async ({
  page,
  request,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  const squad = await (
    await request.get("/api/v1/squad?team_id=TeamA&as_of=2021-08-15")
  ).json();
  const athlete = squad.rows.find(
    (r: { probability: number | null }) => r.probability !== null,
  );
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Squad overview", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "Squad roster" }),
  ).toBeVisible();
  await page.screenshot({ path: "../demo/dashboard.png", fullPage: true });
  await page.goto("/#/athletes/" + athlete.athlete_id);
  await expect(
    page.getByRole("heading", { name: "Personal readiness history" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "AI analysis", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "What influenced the model?" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Open sandbox" }).click();
  await page.getByLabel("Readiness to train", { exact: false }).fill("2");
  await page.getByRole("button", { name: "Run what-if" }).click();
  await expect(
    page.getByRole("heading", { name: "Sandbox result" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Season replay" }).click();
  await expect(
    page.getByRole("button", { name: "Reveal observed outcome" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", {
      name: /^Observed decline$|^No observed decline$|^Outcome unknown$/,
    }),
  ).toHaveCount(0);
  await page.getByRole("button", { name: "Reveal observed outcome" }).click();
  await expect(
    page.getByRole("heading", {
      name: /^Observed decline$|^No observed decline$|^Outcome unknown$/,
    }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Review queue" }).click();
  await page
    .getByPlaceholder("Record an observation for this review episode…")
    .first()
    .fill("Local browser verification");
  await page
    .getByRole("button", { name: /Acknowledge & save|Save review/ })
    .first()
    .click();
  await expect(
    page.getByText("Acknowledged", { exact: true }).first(),
  ).toBeVisible();
  await page.getByRole("link", { name: "Model lab", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Development model comparison" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Dataset & methods" }).click();
  await expect(
    page.getByRole("heading", { name: "SoccerMon", exact: true }),
  ).toBeVisible();
  expect(errors).toEqual([]);
});
test("mobile layout and reduced motion", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Squad roster" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  await page.getByRole("button", { name: "Toggle navigation" }).click();
  await expect(
    page.getByRole("link", { name: "Dataset & methods" }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Dataset & methods" }).click();
  await expect(
    page.getByRole("heading", { name: "SoccerMon", exact: true }),
  ).toBeVisible();
  await page.screenshot({ path: "../demo/mobile.png", fullPage: true });
});
