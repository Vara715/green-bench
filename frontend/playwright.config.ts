import { defineConfig } from "@playwright/test";
import { existsSync } from "node:fs";
export default defineConfig({
  testDir: "./tests",
  workers: 1,
  timeout: 45000,
  use: {
    baseURL: "http://127.0.0.1:5173",
    headless: true,
    launchOptions: {
      executablePath:
        process.env.GREENBENCH_BROWSER ||
        (existsSync("/usr/bin/brave") ? "/usr/bin/brave" : undefined),
    },
  },
  webServer: [
    {
      command: "../.venv/bin/python tests/api_server.py",
      url: "http://127.0.0.1:18631/api/health",
      reuseExistingServer: false,
    },
    {
      command:
        "npm run build -- --outDir node_modules/.cache/greenbench-browser && npm run preview -- --outDir node_modules/.cache/greenbench-browser --host 127.0.0.1 --port 5173 --strictPort",
      env: { VITE_API_URL: "http://127.0.0.1:18631" },
      url: "http://127.0.0.1:5173",
      reuseExistingServer: false,
    },
  ],
});
