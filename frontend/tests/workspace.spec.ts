import { test, expect } from "@playwright/test";
test("campaign forms, real preview validation and request failure", async ({
  page,
}) => {
  await page.route("**/api/**", (r) =>
    r.fulfill({
      json: r.request().url().includes("/api/campaigns")
        ? []
        : {
            campaigns: 0,
            scheduled: 0,
            configurations: 0,
            attempted: 0,
            verified: 0,
            adjusted: 0,
            models: 0,
            recent: [],
            languages: [],
            workloads: [],
          },
    }),
  );
  await page.goto("/");
  await page
    .getByRole("button", { name: "Run Experiment", exact: true })
    .first()
    .click();
  const preview = page.getByRole("button", { name: "Preview configurations" });
  await page.getByLabel("Python", { exact: true }).uncheck();
  await expect(preview).toBeDisabled();
  await page.getByLabel("Rust", { exact: true }).check();
  await page.route("**/api/campaigns/preview", (r) =>
    r.fulfill({ status: 422, json: { detail: "Invalid manifest" } }),
  );
  await preview.click();
  await expect(page.getByRole("alert")).toContainText("Invalid manifest");
});
test("browse a campaign, filter and export, train and predict", async ({
  page,
}) => {
  const c = {
    id: "pilot",
    name: "Test pilot",
    state: "PAUSED",
    stage: "Checkpoint",
    counts: { PENDING: 1, PARTIAL: 1 },
    total: 2,
  };
  const model = {
    id: "test-model",
    mode: "configuration",
    winner: "linear",
    target: "raw_energy_joules",
    stale: false,
  };
  await page.route("**/api/**", async (route) => {
    const path = new URL(route.request().url()).pathname;
    const values: Record<string, unknown> = {
      "/api/campaigns": [c],
      "/api/campaigns/pilot/progress": c,
      "/api/campaigns/pilot/manifest": { mode: "pilot" },
      "/api/dataset": { total: 0, items: [] },
      "/api/system-info": {},
      "/api/models": [model],
      "/api/reports": [],
      "/api/dashboard": {
        recent: [c],
        languages: [],
        workloads: [],
        scheduled: 0,
      },
      "/api/predictions/train": { status: "INSUFFICIENT_DATA" },
      "/api/predictions/predict": {
        predicted_energy_joules: 2.5,
        model_id: model.id,
        disclaimer: "Test fixture",
      },
    };
    await route.fulfill({ json: values[path] ?? {} });
  });
  await page.goto("/");
  await page
    .getByRole("button", { name: "Research campaigns", exact: true })
    .click();
  await expect(page.getByRole("progressbar")).toHaveAttribute("value", "1");
  await page.getByRole("button", { name: "Dataset", exact: true }).click();
  await page.getByLabel("Search", { exact: true }).fill("Rust");
  await expect(page.getByRole("link", { name: "Export CSV" })).toHaveAttribute(
    "href",
    /search=Rust/,
  );
  await expect(
    page.getByText("No records match this selection."),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Model training", exact: true })
    .click();
  await page.getByRole("button", { name: "Train and evaluate" }).click();
  await expect(page.getByRole("status")).toContainText("Insufficient data");
  await page.getByRole("button", { name: "Prediction", exact: true }).click();
  await page.getByLabel("Validated model").selectOption("test-model");
  await page
    .getByRole("button", { name: "Predict energy", exact: true })
    .click();
  await expect(
    page.getByRole("cell", { name: "2.5", exact: true }),
  ).toBeVisible();
});

test("live native pilot from configuration through archive", async ({
  page,
}) => {
  await page.goto("/");
  await page
    .getByRole("button", { name: "Run Experiment", exact: true })
    .first()
    .click();
  await page.getByLabel("Campaign name").fill("Browser verification pilot");
  await page.getByLabel("repetitions", { exact: true }).fill("1");
  await page.getByLabel("warmups", { exact: true }).fill("0");
  await page.getByRole("button", { name: "Preview configurations" }).click();
  await page.getByRole("button", { name: "Save campaign" }).click();
  await page.getByRole("button", { name: "start", exact: true }).click();
  await expect(page.getByRole("progressbar")).toHaveAttribute("value", "1");
  await page.getByRole("button", { name: "Dataset", exact: true }).click();
  await expect(
    page.getByRole("cell", { name: "Python", exact: true }),
  ).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: "Export JSON" }).click();
  expect((await download).suggestedFilename()).toBe("greenbench.json");
  await page
    .getByRole("button", { name: "Research reports", exact: true })
    .click();
  await page.getByRole("button", { name: "Generate report" }).click();
  await expect(page.getByRole("link", { name: "Download ZIP" })).toBeVisible({
    timeout: 30000,
  });
});

test("show loading state until measured dashboard data arrives", async ({
  page,
}) => {
  let release!: () => void;
  const delayed = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/api/dashboard", async (route) => {
    await delayed;
    await route.fulfill({
      json: {
        recent: [],
        languages: [],
        workloads: [],
        scheduled: 0,
        campaigns: 0,
      },
    });
  });
  await page.goto("/");
  await expect(page.getByRole("status")).toContainText("Loading");
  release();
  await expect(
    page.getByRole("heading", { name: "Research coverage" }),
  ).toBeVisible();
});
