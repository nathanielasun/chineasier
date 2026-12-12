import { render } from "svelte/server";
import { expect, test } from "vitest";

import Page from "./+page.svelte";

test("the one page draws nothing yet", () => {
  const { body } = render(Page);
  expect(body.replace(/<!--.*?-->/g, "").trim()).toBe("");
});
