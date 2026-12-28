//! The Tauri shell of the program: one window, which shows the static site that `app/`
//! builds, and the commands of the Rust core. The types of the commands and events are
//! defined once in Rust and generated for the interface (`docs/architecture/00-contracts.md`
//! section 9), by the binary `bindings`.

pub mod profile;

use std::path::{Path, PathBuf};

use contracts::{
    BoundaryError, CaptureKind, Context, CountMs, Device, EdgeKind, Family, MAX_TRIES, MEDIA_ASSET,
    MEDIA_CAPTURE, NodeKind, Pace, PartSignals, ProfileKind, Signals, Skill,
};
use serde::Serialize;
use tauri::Manager;

/// The commands and events that the interface can call and hear, collected once for Tauri
/// and for the generated types, with the shared names of file 00.
///
/// Each type is written once, in the one shape it has both ways (serde's unified mode).
/// The phased mode would split every record that has a field of `Option` in two, one type
/// for each direction, because serde's derive reads a missing `Option` as null: `Signals`
/// would be no object type, though section 5.6 gives it each of its fields both ways and
/// its reader requires them.
#[must_use]
pub fn interface() -> tauri_specta::Builder<tauri::Wry> {
    let builder = tauri_specta::Builder::<tauri::Wry>::new().disable_serde_phases();
    shared_names(builder).commands(tauri_specta::collect_commands![
        profile::profile_list,
        profile::profile_create,
        profile::profile_rename,
        profile::profile_open,
        profile::profile_duplicate,
        profile::profile_import,
        profile::profile_export,
        profile::profile_archive,
        profile::profile_delete,
        profile::profile_guest_start,
        profile::profile_guest_end,
    ])
}

/// An edge and the kinds of node at its two ends, as the bindings' `edges` lists them.
#[derive(Serialize)]
struct Edge {
    edge: EdgeKind,
    from: &'static [NodeKind],
    to: &'static [NodeKind],
}

/// A family and its skills, as the bindings' `families` lists them.
#[derive(Serialize)]
struct FamilySkills {
    family: Family,
    skills: &'static [Skill],
}

/// A kind of node and the most that it can track, as the bindings' `skillsOfKind` lists them.
#[derive(Serialize)]
struct KindSkills {
    kind: NodeKind,
    skills: &'static [Skill],
}

/// Gives the bindings the shared names of the crate `contracts`: each list as a type that
/// is the union of its names and as a constant in file 00's order, and the records that
/// cross a boundary as types. The page spells none of them by hand.
fn shared_names(builder: tauri_specta::Builder<tauri::Wry>) -> tauri_specta::Builder<tauri::Wry> {
    let edges: Vec<Edge> = EdgeKind::ALL
        .iter()
        .map(|&edge| Edge {
            edge,
            from: edge.from_kinds(),
            to: edge.to_kinds(),
        })
        .collect();
    let families: Vec<FamilySkills> = Family::ALL
        .iter()
        .map(|&family| FamilySkills {
            family,
            skills: family.skills(),
        })
        .collect();
    let skills_of_kind: Vec<KindSkills> = NodeKind::ALL
        .iter()
        .map(|&kind| KindSkills {
            kind,
            skills: kind.skills(),
        })
        .collect();
    builder
        .typ::<NodeKind>()
        .typ::<EdgeKind>()
        .typ::<Skill>()
        .typ::<Family>()
        .typ::<Context>()
        .typ::<CaptureKind>()
        .typ::<Device>()
        .typ::<ProfileKind>()
        .typ::<Pace>()
        .typ::<Signals>()
        .typ::<CountMs>()
        .typ::<PartSignals>()
        .typ::<BoundaryError<()>>()
        .constant("nodeKinds", NodeKind::ALL)
        .constant("edges", edges)
        .constant("needs", EdgeKind::NEEDS)
        .constant("containment", EdgeKind::CONTAINMENT)
        .constant("skills", Skill::ALL)
        .constant("families", families)
        .constant("skillsOfKind", skills_of_kind)
        .constant("contexts", Context::ALL)
        .constant("captureKinds", CaptureKind::ALL)
        .constant("devices", Device::ALL)
        .constant("profileKinds", ProfileKind::ALL)
        .constant("paces", Pace::ALL)
        .constant("maxTries", MAX_TRIES)
        .constant("mediaAsset", MEDIA_ASSET)
        .constant("mediaCapture", MEDIA_CAPTURE)
}

/// Where the generated types are kept: `app/src/lib/bindings.ts`.
#[must_use]
pub fn bindings_path() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../app/src/lib/bindings.ts")
}

/// Writes the TypeScript types of the interface to `path`, as the Rust code defines them.
///
/// # Errors
///
/// When the types cannot be rendered or the file cannot be written.
pub fn export_bindings(path: &Path) -> Result<(), specta_typescript::Error> {
    interface().export(specta_typescript::Typescript::default(), path)
}

/// Opens the program's window, and returns when the program ends.
///
/// # Errors
///
/// When Tauri cannot start the program.
pub fn run() -> tauri::Result<()> {
    let interface = interface();
    let app = tauri::Builder::default()
        .invoke_handler(interface.invoke_handler())
        .build(tauri::generate_context!())?;
    // The store is made here, before the event loop, so that a start which fails is
    // returned to `main`: an error of Tauri's `setup` would end the program by a panic.
    app.manage(profile::start(app.handle())?);
    app.run(|_, _| {});
    Ok(())
}
