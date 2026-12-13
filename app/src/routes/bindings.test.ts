import { expect, test } from "vitest";

import { maxTries } from "#lib/bindings.ts";

// A page reaches a file of `src/lib/` as `#lib/` and the file's name with its extension, by
// the `imports` of `package.json`: SvelteKit 3 has no `$lib`.
test("a page reaches the bindings that the Rust code generates as #lib/bindings.ts", () => {
  expect(Number.isInteger(maxTries)).toBe(true);
});
