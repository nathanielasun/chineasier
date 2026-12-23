# `00.a` The scaffold

1. **The folders of the layout are there**
   - test
2. **Nothing under `data/` is seen by git**
   - test
3. **What the tools leave behind is ignored**
   - test
4. **One Cargo workspace at the top**
   - test
5. **The Rust toolchain is pinned**
   - test
6. **The workspace builds with the network unused**
   - test
7. **Tauri is a release of version 2**
   - test
8. **The packages of the interface are required at exact versions**
   - test
9. **The learner crate requires what file 02 chose**
   - test
10. **The program is named `chineasier`**
   - test
11. **The window shows the static site that `app/` builds**
   - test
12. **The frame of the page carries no text**
   - test
13. **A content security policy is set**
   - test
14. **Svelte's components are compiled in runes mode**
   - test
15. **The types of the interface are generated from Rust**
   - test
16. **The built program, once started, is still running after five seconds**
   - test, slow
17. **`pipeline/` is a uv project that requires Python 3.15**
   - test
18. **`uv run --offline --no-sync pipeline --help`, run from `pipeline/`**
   - test
19. **`uv run --offline --no-sync --project speech python -u -c "import speech"`**
   - test
20. **`python3 tools/setup --offline` exits with status 0**
   - test
21. **`python3 tools/gate --checks` prints the commands**
   - test
22. **No command of that list can reach the network**
   - test
23. **Where the dependencies have not been installed, the gate gives no verdict**
   - test
24. **A Rust file that the formatter would change, a clippy warning, and a failing test of a crate**
   - test, slow
25. **A file under `app/` that prettier would change, an eslint error, a type error that svelte-check finds, and a failing vitest test**
   - test, slow
26. **In each Python package, a file that ruff would format, a lint error, a type error that mypy finds, and a failing pytest test**
   - test, slow
27. **A failing acceptance test in each of the folders `rust/`, `web/`, `pipeline/` and `speech/`**
   - test, slow
28. **An expression of licences is allowed**
   - test
29. **A dependency whose licence is not allowed fails the gate**
   - test
30. **The dependencies are read where they are locked and installed**
   - test
31. **A file under `data/` that git tracks fails the gate.**
   - test
32. **A content security policy that names a host fails the gate.**
   - test
33. **A crate that speaks to the network, among the workspace's dependencies, fails the gate**
   - test
34. **A Python module of either package that imports a module of the network fails the gate**
   - test
35. **The address of a host other than `localhost`, written in the program's own sources**
   - test
36. **A Rust test marked `should_panic` that passes is read as passed.**
   - test
37. **A runner that fails though every named test passed fails the gate.**
   - test
38. **An error inside the gate is no verdict.**
   - test
39. **The gate's git commands act on the folder they are given, whatever git's own variables say.**
   - test
40. **A file that no tool reads fails the gate.**
   - test, slow
41. **A source that is not UTF-8 fails the gate.**
   - test
42. **A slow test's result that was made on another tree is owed.**
   - test
43. **What the outline asks of the gate, and the gate does not yet do, is owed.**
   - test
44. **Each Python package requires its build backend as a range within one minor series of uv.**
   - test
45. **A file of the interface reaches `app/src/lib/` as `#lib/` and the file's name with its extension.**
   - test
46. **The settings of mypy, of pytest and of ruff have one home in each package.**
   - test
47. **At a terminal the gate says what it is doing.**
   - test
48. **A test that skips itself for a file under `data/` fails, unless the gate is told with `--no-data` that nothing was fetched and the file is not there: then it is owed.**
   - test
