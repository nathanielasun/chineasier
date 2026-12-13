// The session's log, in the form of harness/F.6/SESSION.md. Lines are kept here and sent
// to the application between the parts of the session, never while a leg is drawn, so that
// writing them costs no frame.

export function invoke(command, args) {
  return window.__TAURI__.core.invoke(command, args);
}

const kept = [];

/** A number as the form writes it: decimal, a full stop for a fraction, no exponent. */
export function num(value) {
  if (!Number.isFinite(value)) return "0";
  if (Number.isInteger(value)) return String(value);
  return value.toFixed(3).replace(/0+$/, "").replace(/\.$/, "");
}

/** A line of a keyword and its fields, each `name=value`. */
export function line(keyword, fields = {}) {
  const words = [keyword];
  for (const [name, value] of Object.entries(fields)) {
    words.push(`${name}=${typeof value === "number" ? num(value) : String(value).replace(/\s+/g, "_")}`);
  }
  kept.push(words.join(" "));
}

/** A line written as it is, such as `face` with the rest of the line. */
export function raw(text) {
  kept.push(text);
}

/** Sends the lines kept so far to the application, which appends them to the log. */
export async function flush() {
  if (kept.length === 0) return;
  const lines = kept.splice(0, kept.length);
  await invoke("log_lines", { lines });
}
