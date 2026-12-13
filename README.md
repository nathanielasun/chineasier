# chineasier
AV-first introduction to mandarin skipping phonetic character introduction in favor of strengthening object/concept mandarin intuition.

## Development

The tree is laid out as `docs/architecture/README.md` says under "Architecture". Each
language's tools are pinned and locked: Rust by `rust-toolchain.toml` and `Cargo.lock`,
the interface by `app/package.json` and `app/pnpm-lock.yaml`, and the two Python packages
by a `uv.lock` each. `cargo` (with `rustup`), `pnpm` and `uv` must be on the path; the rest
is installed by the first command below.

| To | Run, from the top of the tree |
|---|---|
| Set up | `python3 tools/setup`, which installs every dependency from the lock files. With `--offline` it takes them from the tools' caches and uses no network. |
| Start the program | `pnpm --dir app tauri dev` |
| Build the program | `pnpm --dir app tauri build`, which leaves the application under `target/release/bundle/`. |
| Run the gate | `python3 tools/gate`, whose options `tools/gate/README.md` gives. |

The names that every part of the program shares are those of
`docs/architecture/00-contracts.md`: the kinds of node and of edge, the skills, the forms
of an ID, the records that cross a boundary. Each is written once as code. For Rust that
is the crate `crates/contracts/`. For the interface it is `app/src/lib/bindings.ts`, which
is generated from that crate and never edited by hand:
`cargo run --package chineasier --bin bindings` writes it, and the gate fails when it is
stale. A page imports from `app/src/lib/` by `#lib/` and the file's name with its
extension, as `import { maxTries } from "#lib/bindings.ts"`, which the `imports` of
`app/package.json` declare, since SvelteKit 3 has no `$lib`. For Python it is `contracts.py`, kept the same byte for byte in
`pipeline/src/pipeline/` and `speech/src/speech/`. No other code spells one of these names
by hand. While the program is being built, a change to them is the lead's to make, with
file 00's text (`docs/orchestration/README.md`, section 8).
