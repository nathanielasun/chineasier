// SvelteKit builds the interface as a static site, which the program's window shows: the
// static adapter writes it to `build/`, and the root layout switches rendering on a server
// off (`src/routes/+layout.ts`). Every component is compiled in runes mode.
import adapter from "@sveltejs/adapter-static";
import { vitePreprocess } from "@sveltejs/vite-plugin-svelte";

/** @type {import('@sveltejs/kit').Config} */
const config = {
  preprocess: vitePreprocess(),
  compilerOptions: {
    runes: true,
  },
  kit: {
    adapter: adapter({ fallback: "index.html" }),
  },
};

export default config;
