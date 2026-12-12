// The interface's build and its tests. Tauri's development command starts this server on
// a fixed port, which `src-tauri/tauri.conf.json` names as `devUrl`.
import { sveltekit } from "@sveltejs/kit/vite";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [sveltekit()],
  clearScreen: false,
  server: {
    host: "localhost",
    port: 1420,
    strictPort: true,
  },
  test: {
    dir: "src",
    include: ["**/*.test.ts"],
    environment: "node",
  },
});
