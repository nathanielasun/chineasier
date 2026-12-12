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
