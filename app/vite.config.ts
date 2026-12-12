// The interface's build and its tests. SvelteKit takes its options here, as its Vite plugin's
// own: it builds the interface as a static site, which the program's window shows. The
// static adapter writes it to `build/`, and the root layout switches rendering on a server
// off (`src/routes/+layout.ts`). Every component is compiled in runes mode.
//
// Tauri's development command starts this server on a fixed port, which
// `src-tauri/tauri.conf.json` names as `devUrl`.
import adapter from "@sveltejs/adapter-static";
import { sveltekit } from "@sveltejs/kit/vite";
import { vitePreprocess } from "@sveltejs/vite-plugin-svelte";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [
    sveltekit({
      adapter: adapter({ fallback: "index.html" }),
      preprocess: vitePreprocess(),
      compilerOptions: {
        runes: true,
      },
    }),
  ],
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
