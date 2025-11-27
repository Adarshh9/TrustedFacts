import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const rootDir = dirname(fileURLToPath(import.meta.url));
const testsDir = resolve(rootDir, "..", "tests", "frontend");
const testsGlob = `${testsDir.replace(/\\/g, "/")}/**/*.test.{js,jsx}`;

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
  test: {
    environment: "jsdom",
    include: [testsGlob],
    setupFiles: [resolve(testsDir, "setupTests.js")],
    coverage: {
      reporter: ["text", "html"],
    },
  },
});
