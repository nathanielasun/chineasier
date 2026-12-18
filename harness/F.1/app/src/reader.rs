//! The reader of the private multitouch framework (file 03 section 4.1), logged beside the
//! documented path. The framework is opened at run time with `dlopen`, so that a machine
//! without it, or a framework that lacks a function, is reported and not a failure to start.
//!
//! The binding is declared from the sources of the look-up and from the symbols this machine's
//! copy exports (`dyld_info -exports` on the shared cache, read without running it):
//!
//! - the callback is given the device, a pointer to the contacts of one scan, their count,
//!   the scan's time and its frame number, and returns a number, zero (file 03). The count and
//!   the frame are read as 32-bit integers, the lower half of the register either way;
//! - a contact's record is 96 bytes (file 03). The framework does not give its length, so the
//!   first scans of each count of contacts are checked, one contact, two, three and more each
//!   apart, since a wrong length shows only from the second record on: identifiers small,
//!   states known, positions on the pad, the record's own frame and time matching the scan's.
//!   Where a check fails, the reader logs `reader_ended` with `checks_failed`, the check, and
//!   the scan as the callback gave it, and goes on raw-only for the rest of that start of the
//!   reader: it reads no field, and writes each scan's bytes as a `rawscan` line, so that a
//!   failed check does not cost the bytes that settle the record's layout (R3 of the build's
//!   repair). Where no device is found, it logs `reader_ended` with `no_device` and stops.
//!
//! Every contact is logged whole, its 96 bytes in hexadecimal, beside the fields read from it:
//! the float at byte 52, which file 03 takes for the pressure, and the float at byte 48, which
//! the open sources point at (the brief, "The private framework's record is not settled").
//!
//! The reader runs only while a part asks for it; `--self-check` lists the devices and their
//! sizes and checks that every declared function is found, and registers no callback and
//! starts no device.

use std::collections::{HashMap, HashSet, VecDeque};
use std::ffi::{CStr, c_void};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Mutex, OnceLock};

use objc2_core_foundation::CFArray;
use serde_json::json;

use crate::clock::now_ms;
use crate::{fields, log, stream};

const FRAMEWORK: &CStr = c"/System/Library/PrivateFrameworks/MultitouchSupport.framework/MultitouchSupport";
/// The length of a contact's record, from file 03.
pub const RECORD: usize = 96;
/// How many scans of each count of contacts are checked before the reader trusts that count
/// (R9 of the build's repair).
const CHECKED_SCANS: u32 = 30;
/// The states of a contact that touch the pad (SESSION.md, `contact`): 3 makes touch, 4
/// touching, 5 breaks touch. The others are the pad's near-sensing of a finger.
const TOUCHING: [i32; 3] = [3, 4, 5];
/// A palm's arrival is not counted again within this long of the last one (W5 of the build's
/// fifth round).
const PALM_AGAIN_MS: f64 = 300.0;
/// A palm's arrival is counted only where the contact already touching has travelled at least
/// `PALM_TRAVEL_MM` in the `PALM_TRAVEL_MS` before the other came into touch (X2 of the build's
/// fifth round): the finger's own landing beside a resting heel, which has not travelled, is none.
/// The bar is 4 mm (Y1 of the fifth round's last pass): at 2 mm a resting heel's own jitter
/// passed it a third of the time.
const PALM_TRAVEL_MM: f64 = 4.0;
const PALM_TRAVEL_MS: f64 = 200.0;

type Device = *mut c_void;
type Callback = extern "C" fn(Device, *const u8, i32, f64, i32) -> i32;

/// The functions the binding declares, by name, with the C declaration each is used as.
pub const DECLARED: [(&str, &str); 12] = [
    ("MTDeviceCreateList", "CFArrayRef (void)"),
    ("MTDeviceCreateDefault", "MTDeviceRef (void)"),
    ("MTDeviceIsBuiltIn", "bool (MTDeviceRef)"),
    ("MTDeviceIsOpaqueSurface", "bool (MTDeviceRef)"),
    ("MTDeviceGetFamilyID", "OSStatus (MTDeviceRef, int *)"),
    ("MTDeviceGetDriverType", "OSStatus (MTDeviceRef, int *)"),
    ("MTDeviceGetSensorDimensions", "OSStatus (MTDeviceRef, int *rows, int *cols)"),
    ("MTDeviceGetSensorSurfaceDimensions", "OSStatus (MTDeviceRef, int *, int *)"),
    ("MTRegisterContactFrameCallback", "void (MTDeviceRef, callback)"),
    ("MTUnregisterContactFrameCallback", "void (MTDeviceRef, callback)"),
    ("MTDeviceStart", "OSStatus (MTDeviceRef, int)"),
    ("MTDeviceStop", "OSStatus (MTDeviceRef)"),
];

struct Framework {
    create_list: unsafe extern "C" fn() -> *const CFArray,
    create_default: unsafe extern "C" fn() -> Device,
    is_built_in: unsafe extern "C" fn(Device) -> bool,
    is_opaque: unsafe extern "C" fn(Device) -> bool,
    family: unsafe extern "C" fn(Device, *mut i32) -> i32,
    driver: unsafe extern "C" fn(Device, *mut i32) -> i32,
    sensor: unsafe extern "C" fn(Device, *mut i32, *mut i32) -> i32,
    surface: unsafe extern "C" fn(Device, *mut i32, *mut i32) -> i32,
    register: unsafe extern "C" fn(Device, Callback),
    unregister: unsafe extern "C" fn(Device, Callback),
    start: unsafe extern "C" fn(Device, i32) -> i32,
    stop: unsafe extern "C" fn(Device) -> i32,
}

/// The device pointer, kept between starts of the reader.
struct Held(Device);
// SAFETY: the framework's device is an opaque reference used from any thread by its own
// callback thread; the harness only passes it back to the framework.
unsafe impl Send for Held {}

static OPENED: OnceLock<Result<Framework, String>> = OnceLock::new();
static DEVICE: Mutex<Option<Held>> = Mutex::new(None);
static RUNNING: AtomicBool = AtomicBool::new(false);
static ENDED: AtomicBool = AtomicBool::new(false);

fn symbol(handle: *mut c_void, name: &str) -> Result<*mut c_void, String> {
    let c_name = std::ffi::CString::new(name).map_err(|e| e.to_string())?;
    // SAFETY: `handle` came from dlopen and the name is a C string.
    let found = unsafe { libc::dlsym(handle, c_name.as_ptr()) };
    if found.is_null() { Err(format!("{name} is not found")) } else { Ok(found) }
}

/// Which declared functions this machine's framework has: (name, found).
#[must_use]
pub fn symbols() -> Result<Vec<(&'static str, bool)>, String> {
    let handle = open_handle()?;
    Ok(DECLARED.iter().map(|(name, _)| (*name, symbol(handle, name).is_ok())).collect())
}

fn open_handle() -> Result<*mut c_void, String> {
    // SAFETY: the path is a C string; the framework stays loaded for the process's life.
    let handle = unsafe { libc::dlopen(FRAMEWORK.as_ptr(), libc::RTLD_NOW | libc::RTLD_LOCAL) };
    if handle.is_null() {
        // SAFETY: dlerror gives a C string or null.
        let why = unsafe {
            let error = libc::dlerror();
            if error.is_null() { "unknown".to_string() } else { CStr::from_ptr(error).to_string_lossy().into_owned() }
        };
        return Err(format!("the framework could not be opened: {why}"));
    }
    Ok(handle)
}

fn framework() -> Result<&'static Framework, String> {
    let opened = OPENED.get_or_init(|| {
        let handle = open_handle()?;
        let get = |name: &str| symbol(handle, name);
        // SAFETY: each pointer is the framework's function of that name, used with the
        // declaration that DECLARED gives it.
        unsafe {
            Ok(Framework {
                create_list: std::mem::transmute::<*mut c_void, unsafe extern "C" fn() -> *const CFArray>(get("MTDeviceCreateList")?),
                create_default: std::mem::transmute::<*mut c_void, unsafe extern "C" fn() -> Device>(get("MTDeviceCreateDefault")?),
                is_built_in: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device) -> bool>(get("MTDeviceIsBuiltIn")?),
                is_opaque: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device) -> bool>(get("MTDeviceIsOpaqueSurface")?),
                family: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, *mut i32) -> i32>(get("MTDeviceGetFamilyID")?),
                driver: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, *mut i32) -> i32>(get("MTDeviceGetDriverType")?),
                sensor: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, *mut i32, *mut i32) -> i32>(get(
                    "MTDeviceGetSensorDimensions",
                )?),
                surface: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, *mut i32, *mut i32) -> i32>(get(
                    "MTDeviceGetSensorSurfaceDimensions",
                )?),
                register: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, Callback)>(get("MTRegisterContactFrameCallback")?),
                unregister: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, Callback)>(get("MTUnregisterContactFrameCallback")?),
                start: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device, i32) -> i32>(get("MTDeviceStart")?),
                stop: std::mem::transmute::<*mut c_void, unsafe extern "C" fn(Device) -> i32>(get("MTDeviceStop")?),
            })
        }
    });
    opened.as_ref().map_err(Clone::clone)
}

/// What the framework says of one device.
#[derive(Debug, Clone)]
pub struct Described {
    pub device: Device,
    pub built_in: bool,
    pub opaque: bool,
    pub family: i32,
    pub driver: i32,
    pub sensor: (i32, i32),
    pub surface: (i32, i32),
}

fn describe_device(fw: &Framework, device: Device) -> Described {
    let (mut family, mut driver, mut rows, mut cols, mut width, mut height) = (0, 0, 0, 0, 0, 0);
    // SAFETY: `device` is one the framework gave; each out pointer is a valid i32.
    unsafe {
        (fw.family)(device, &raw mut family);
        (fw.driver)(device, &raw mut driver);
        (fw.sensor)(device, &raw mut rows, &raw mut cols);
        (fw.surface)(device, &raw mut width, &raw mut height);
        Described {
            device,
            built_in: (fw.is_built_in)(device),
            opaque: (fw.is_opaque)(device),
            family,
            driver,
            sensor: (rows, cols),
            surface: (width, height),
        }
    }
}

/// The devices the framework lists. Starts nothing and registers nothing.
///
/// # Errors
///
/// Where the framework or a declared function is not found.
pub fn devices() -> Result<Vec<Described>, String> {
    let fw = framework()?;
    // SAFETY: the list is a CFArray of devices, which the harness keeps for the process's life.
    let list = unsafe { (fw.create_list)() };
    if list.is_null() {
        return Ok(Vec::new());
    }
    // SAFETY: not null, and a CFArray as the framework declares it.
    let list = unsafe { &*list };
    let count = list.count();
    Ok((0..count)
        .map(|index| {
            // SAFETY: the index is within the array.
            let device = unsafe { list.value_at_index(index) }.cast_mut();
            describe_device(fw, device)
        })
        .collect())
}

/// The device the reader reads: the trackpad, and not a Touch Bar, which a machine may list
/// first. Of the devices built in, the one with the largest surface; else of all.
#[must_use]
pub fn choose(listed: &[Described]) -> Option<usize> {
    let area = |d: &Described| i64::from(d.surface.0) * i64::from(d.surface.1);
    let best = |built_in_only: bool| {
        listed
            .iter()
            .enumerate()
            .filter(|(_, d)| d.built_in || !built_in_only)
            .max_by_key(|(_, d)| area(d))
            .map(|(index, _)| index)
    };
    best(true).or_else(|| best(false))
}

/// How [`choose`] chose, in words, for the device line of the log: the choice is by surface,
/// and not by the match with the documented path's size that file 03 has (R13 of the build's
/// repair leaves it so, and the note of statement 1 says it).
#[must_use]
pub fn chosen_by(listed: &[Described], chosen: Option<usize>) -> &'static str {
    match chosen.and_then(|index| listed.get(index)) {
        Some(d) if d.built_in => "the built-in device with the largest surface",
        Some(_) => "the device with the largest surface, none being built in",
        None => "the framework's default device, none being listed",
    }
}

/// What the self-check says of the framework.
#[must_use]
pub fn report() -> Vec<String> {
    let mut lines = Vec::new();
    match symbols() {
        Ok(found) => {
            let missing: Vec<&str> = found.iter().filter(|(_, ok)| !ok).map(|(name, _)| *name).collect();
            lines.push(format!(
                "private framework: opened; {} of {} declared functions found{}",
                found.len() - missing.len(),
                found.len(),
                if missing.is_empty() { String::new() } else { format!(", missing: {}", missing.join(", ")) }
            ));
        }
        Err(error) => {
            lines.push(format!("private framework: {error}"));
            return lines;
        }
    }
    match devices() {
        Ok(list) if list.is_empty() => lines.push("private framework: no device listed".to_string()),
        Ok(list) => {
            for (index, d) in list.iter().enumerate() {
                lines.push(format!(
                    "private device {index}: built in {}, opaque surface {}, family {}, driver type {}, sensor {} by {}, surface {} by {} (unit not known)",
                    d.built_in, d.opaque, d.family, d.driver, d.sensor.0, d.sensor.1, d.surface.0, d.surface.1
                ));
            }
            if let Some(index) = choose(&list) {
                lines.push(format!(
                    "private framework: the reader would read device {index}, {}",
                    chosen_by(&list, Some(index))
                ));
            }
        }
        Err(error) => lines.push(format!("private framework: {error}")),
    }
    lines.push("private framework: no callback registered, no device started".to_string());
    lines
}

// ---------------------------------------------------------------------------------------
// The callback and its checks.

struct Scans {
    /// For each count of contacts, how many scans of that count this start of the reader has
    /// checked.
    checked: HashMap<usize, u32>,
    /// Set by a failed check: the rest of this start of the reader is raw-only.
    raw_only: bool,
    /// Live identifiers of contacts and the stroke each belongs to.
    strokes: HashMap<i32, u64>,
    next_stroke: u64,
    next_scan: u64,
    /// The identifiers that were in a touching state in the last scan, for a palm's arrival.
    touching: HashSet<i32>,
    /// For each stroke touching in the last scan, its touching samples of the last
    /// `PALM_TRAVEL_MS`, as (rx, x, y), for the travel a palm's arrival asks of the other contact.
    recent: HashMap<u64, VecDeque<(f64, f64, f64)>>,
    /// When the last palm's arrival was counted.
    last_palm_rx: f64,
}

static SCANS: Mutex<Option<Scans>> = Mutex::new(None);
fn base() -> u64 {
    crate::clock::numbers_base()
}

fn f32_at(record: &[u8], offset: usize) -> f32 {
    f32::from_le_bytes([record[offset], record[offset + 1], record[offset + 2], record[offset + 3]])
}

fn i32_at(record: &[u8], offset: usize) -> i32 {
    i32::from_le_bytes([record[offset], record[offset + 1], record[offset + 2], record[offset + 3]])
}

fn f64_at(record: &[u8], offset: usize) -> f64 {
    let mut bytes = [0u8; 8];
    bytes.copy_from_slice(&record[offset..offset + 8]);
    f64::from_le_bytes(bytes)
}

fn hex(record: &[u8]) -> String {
    use std::fmt::Write as _;
    record.iter().fold(String::with_capacity(record.len() * 2), |mut out, b| {
        let _ = write!(out, "{b:02x}");
        out
    })
}

/// What is wrong with one contact of a scan being checked, if anything.
fn check(record: &[u8], frame: i32, timestamp: f64) -> Option<String> {
    let identifier = i32_at(record, 16);
    let state = i32_at(record, 20);
    let (x, y) = (f32_at(record, 32), f32_at(record, 36));
    if !(0..=64).contains(&identifier) {
        return Some(format!("identifier {identifier} outside 0 to 64"));
    }
    if !(0..=7).contains(&state) {
        return Some(format!("state {state} outside 0 to 7"));
    }
    if !(x.is_finite() && y.is_finite() && (-0.05..=1.05).contains(&x) && (-0.05..=1.05).contains(&y)) {
        return Some(format!("position {x}, {y} not on the pad"));
    }
    if i32_at(record, 0) != frame {
        return Some(format!("the record's frame {} is not the scan's {frame}", i32_at(record, 0)));
    }
    if (f64_at(record, 8) - timestamp).abs() > 1.0 {
        return Some(format!("the record's time {} is not the scan's {timestamp}", f64_at(record, 8)));
    }
    None
}

/// No device, or no framework: the reader logs its end and stops.
fn no_device(detail: &str) {
    if ENDED.swap(true, Ordering::SeqCst) {
        return;
    }
    log::put("event", fields! {"name" => "reader_ended", "cause" => "no_device", "detail" => detail});
    stream::send(json!({"type": "reader", "ended": "no_device", "detail": detail}));
    // Stopped from another thread than the framework's own.
    std::thread::spawn(stop);
}

/// A check of the first scans failed: the event carries the check and the scan as the
/// callback gave it, its count, time and frame and its bytes, and the reader goes on raw-only.
fn checks_failed(check: &str, count: i32, timestamp: f64, frame: i32, bytes: &[u8]) {
    log::put(
        "event",
        fields! {
            "name" => "reader_ended", "cause" => "checks_failed", "check" => check,
            "count" => count, "cb_time" => timestamp, "cb_frame" => frame, "raw" => hex(bytes),
        },
    );
    stream::send(json!({"type": "reader", "ended": "checks_failed", "raw_only": true, "check": check}));
}

/// One scan of the raw-only reader: no field read, the bytes as given.
fn rawscan(count: i32, timestamp: f64, frame: i32, bytes: &[u8], rx: f64) {
    log::put(
        "rawscan",
        fields! {
            "t" => timestamp * 1000.0, "rx" => rx, "count" => count, "cb_time" => timestamp,
            "cb_frame" => frame, "raw" => hex(bytes),
        },
    );
}

extern "C" fn on_scan(_device: Device, contacts: *const u8, count: i32, timestamp: f64, frame: i32) -> i32 {
    if !RUNNING.load(Ordering::SeqCst) || ENDED.load(Ordering::SeqCst) {
        return 0;
    }
    let rx = now_ms();
    let given = count;
    let count = usize::try_from(count).unwrap_or(0).min(64);
    // SAFETY: the framework gives `count` records of RECORD bytes from `contacts`. That many
    // bytes are read, and no more, whatever the checks find; none where the pointer is null.
    let bytes = if count == 0 || contacts.is_null() {
        &[][..]
    } else {
        unsafe { std::slice::from_raw_parts(contacts, count * RECORD) }
    };
    take_scan(given, contacts.is_null(), bytes, timestamp, frame, rx);
    0
}

/// What the reader does with one scan once the callback has taken it apart: the count it was
/// given, whether the contacts came as a null pointer, the bytes of its records (as many as the
/// count, at most 64, and none where the pointer was null), its time in seconds and its frame,
/// and when it was received. Any thread.
pub fn take_scan(given: i32, null: bool, bytes: &[u8], timestamp: f64, frame: i32, rx: f64) {
    let count = usize::try_from(given).unwrap_or(0).min(64);
    let pen_at = crate::capture::PEN_AT.lock().map(|p| *p).unwrap_or((0.0, 0.0, false));
    let mut held = SCANS.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    let scans = held.get_or_insert_with(|| Scans {
        checked: HashMap::new(),
        raw_only: false,
        strokes: HashMap::new(),
        next_stroke: base(),
        next_scan: base(),
        touching: HashSet::new(),
        recent: HashMap::new(),
        last_palm_rx: f64::NEG_INFINITY,
    });
    if scans.raw_only {
        drop(held);
        rawscan(given, timestamp, frame, bytes, rx);
        return;
    }
    let checked = scans.checked.entry(count).or_insert(0);
    let wrong = if null && count > 0 {
        Some("the contacts were given as a null pointer".to_string())
    } else if count > 0 && *checked < CHECKED_SCANS {
        *checked += 1;
        bytes.chunks_exact(RECORD).enumerate().find_map(|(index, record)| {
            check(record, frame, timestamp).map(|wrong| format!("contact {} of {count}: {wrong}", index + 1))
        })
    } else {
        None
    };
    if let Some(wrong) = wrong {
        scans.raw_only = true;
        drop(held);
        checks_failed(&wrong, given, timestamp, frame, bytes);
        return;
    }
    let scan = scans.next_scan;
    scans.next_scan += 1;
    let present: Vec<i32> = bytes.chunks_exact(RECORD).map(|r| i32_at(r, 16)).collect();
    scans.strokes.retain(|identifier, _| present.contains(identifier));
    // The contact nearest the documented pen is the pen; the others are `other`.
    let nearest = if pen_at.2 {
        bytes
            .chunks_exact(RECORD)
            .map(|r| {
                let (dx, dy) = (f64::from(f32_at(r, 32)) - pen_at.0, f64::from(f32_at(r, 36)) - pen_at.1);
                dx * dx + dy * dy
            })
            .enumerate()
            .min_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(index, _)| index)
    } else {
        None
    };
    let mut lines = Vec::with_capacity(count);
    let mut touching_now: Vec<(i32, u64)> = Vec::new();
    let mut touching_at: Vec<(u64, f64, f64)> = Vec::new();
    for (index, record) in bytes.chunks_exact(RECORD).enumerate() {
        let identifier = i32_at(record, 16);
        let stroke = *scans.strokes.entry(identifier).or_insert_with(|| {
            let s = scans.next_stroke;
            scans.next_stroke += 1;
            s
        });
        if TOUCHING.contains(&i32_at(record, 20)) {
            touching_now.push((identifier, stroke));
            touching_at.push((stroke, f64::from(f32_at(record, 32)), f64::from(f32_at(record, 36))));
        }
        lines.push(fields! {
            "t" => timestamp * 1000.0, "rx" => rx, "scan" => scan, "stroke" => stroke,
            "x" => f32_at(record, 32), "y" => f32_at(record, 36),
            "pressure" => f32_at(record, 52), "f48" => f32_at(record, 48),
            "raw" => hex(record), "role" => if nearest == Some(index) { "pen" } else { "other" },
            "identifier" => identifier, "state" => i32_at(record, 20), "frame" => frame,
        });
    }
    keep_recent(scans, &touching_at, rx);
    let palm = palm_arrives(scans, &touching_now, rx);
    drop(held);
    // The pen's contact of this scan, for the force of part 19's brush (N2 of round seven, `force.rs`).
    let pen = nearest.and_then(|index| bytes.chunks_exact(RECORD).nth(index)).map(|record| {
        (f64::from(f32_at(record, 32)), f64::from(f32_at(record, 36)), f64::from(f32_at(record, 52)))
    });
    crate::force::scan(rx, pen);
    for line in lines {
        log::put("contact", line);
    }
    if let Some((arriving, touching, stroke)) = palm {
        log::put(
            "event",
            fields! {"rx" => rx, "name" => "palm_arrives", "arriving" => arriving, "touching" => touching, "stroke" => stroke},
        );
        stream::send(json!({"type": "palm"}));
    }
}

/// Keeps, for each stroke touching in this scan, its touching samples of the last
/// `PALM_TRAVEL_MS`, this scan's included; a stroke not touching now is let go. Whatever the part.
fn keep_recent(scans: &mut Scans, touching_at: &[(u64, f64, f64)], rx: f64) {
    scans.recent.retain(|stroke, _| touching_at.iter().any(|(touching, ..)| touching == stroke));
    for &(stroke, x, y) in touching_at {
        let samples = scans.recent.entry(stroke).or_default();
        samples.push_back((rx, x, y));
        while samples.front().is_some_and(|(at, ..)| rx - at > PALM_TRAVEL_MS) {
            samples.pop_front();
        }
    }
}

/// How far a stroke has travelled over its samples kept by [`keep_recent`], in mm by the documented
/// device's size, the length of the path from sample to sample.
fn travelled_mm(samples: Option<&VecDeque<(f64, f64, f64)>>, (width, height): (f64, f64)) -> f64 {
    samples.map_or(0.0, |samples| {
        samples.iter().zip(samples.iter().skip(1)).map(|(a, b)| ((b.1 - a.1) * width).hypot((b.2 - a.2) * height)).sum()
    })
}

/// Part 5's palm, counted from the private path in the slow stroke while the pad is held (W5 of
/// the build's fifth round): a contact that comes into a touching state while another contact is
/// touching, whichever of the two began first, and not again within `PALM_AGAIN_MS` of the last
/// one counted; and only where a contact already touching has travelled at least `PALM_TRAVEL_MM`
/// in the `PALM_TRAVEL_MS` before (X2), so that the finger's own landing beside a resting heel is
/// none. Where the documented device's size is not yet known, the travel cannot be measured in mm
/// and nothing is counted. Gives the identifier of the contact arriving, that of the contact
/// touching (of those that travelled so far, the one that travelled furthest: the drawing finger),
/// and the stroke of the one arriving. Keeps which contacts touch, scan by scan, whatever the part.
fn palm_arrives(scans: &mut Scans, touching_now: &[(i32, u64)], rx: f64) -> Option<(i32, i32, u64)> {
    let arrived: Vec<(i32, u64)> =
        touching_now.iter().copied().filter(|(identifier, _)| !scans.touching.contains(identifier)).collect();
    scans.touching = touching_now.iter().map(|(identifier, _)| *identifier).collect();
    let (part, tag) = log::part();
    if part != 5 || tag != "slow" || !crate::mode::ON.load(Ordering::SeqCst) || rx - scans.last_palm_rx < PALM_AGAIN_MS {
        return None;
    }
    let mm = crate::capture::DEVICE_MM.lock().ok().and_then(|known| *known)?;
    let found = arrived.iter().find_map(|&(arriving, stroke)| {
        touching_now
            .iter()
            .filter(|(other, _)| *other != arriving)
            .map(|&(touching, other_stroke)| (touching, travelled_mm(scans.recent.get(&other_stroke), mm)))
            .filter(|&(_, travel)| travel >= PALM_TRAVEL_MM)
            .max_by(|a, b| a.1.total_cmp(&b.1))
            .map(|(touching, _)| (arriving, touching, stroke))
    })?;
    scans.last_palm_rx = rx;
    Some(found)
}

/// Starts or stops the reader, as a part asks.
pub fn switch(on: bool) {
    if on { start() } else { stop() }
}

/// Whether the reader is running now.
#[must_use]
pub fn running() -> bool {
    RUNNING.load(Ordering::SeqCst) && !ENDED.load(Ordering::SeqCst)
}

fn start() {
    if RUNNING.load(Ordering::SeqCst) {
        return;
    }
    // A rehearsal never opens the framework, registers no callback and starts no device, so
    // that no contact of the owner's hand on the real trackpad enters it (`run.rs`). Its device
    // is made up, and its scans are played into the same function the callback calls.
    if crate::run::rehearsal() {
        let mut held = DEVICE.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
        if held.is_none() {
            let (width, height) = crate::rehearsal::PRIVATE_DEVICE;
            log::put(
                "device",
                fields! {
                    "path" => "private", "width" => width, "height" => height, "built_in" => 1,
                    "devices_listed" => 0, "chosen_by" => "made up by the rehearsal, which opens no framework",
                },
            );
            *held = Some(Held(std::ptr::null_mut()));
        }
        drop(held);
        begin_scans();
        log::put("event", fields! {"name" => "reader_started", "status" => 0, "played" => 1});
        stream::send(json!({"type": "reader", "running": true}));
        return;
    }
    let fw = match framework() {
        Ok(fw) => fw,
        Err(error) => {
            ENDED.store(false, Ordering::SeqCst);
            no_device(&error);
            return;
        }
    };
    let mut held = DEVICE.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    if held.is_none() {
        let listed = devices().unwrap_or_default();
        let index = choose(&listed);
        let how = chosen_by(&listed, index);
        let chosen = index.map(|index| listed[index].device);
        // SAFETY: the framework's default device, where none is listed.
        let device = chosen.unwrap_or_else(|| unsafe { (fw.create_default)() });
        if device.is_null() {
            drop(held);
            ENDED.store(false, Ordering::SeqCst);
            no_device("the framework lists no device and has no default");
            return;
        }
        let d = describe_device(fw, device);
        log::put(
            "device",
            fields! {
                "path" => "private", "width" => d.surface.0, "height" => d.surface.1,
                "rows" => d.sensor.0, "cols" => d.sensor.1, "family" => d.family, "driver" => d.driver,
                "built_in" => i32::from(d.built_in), "devices_listed" => listed.len(),
                "chosen_by" => how,
            },
        );
        *held = Some(Held(device));
    }
    let Some(Held(device)) = held.as_ref().map(|h| Held(h.0)) else {
        return;
    };
    drop(held);
    begin_scans();
    // SAFETY: the device is the framework's; the callback has the declared form and lives for
    // the process's life.
    let status = unsafe {
        (fw.register)(device, on_scan);
        (fw.start)(device, 0)
    };
    log::put("event", fields! {"name" => "reader_started", "status" => status});
    stream::send(json!({"type": "reader", "running": true}));
}

/// What every start of the reader does before its first scan, played or not.
fn begin_scans() {
    ENDED.store(false, Ordering::SeqCst);
    // A new start of the reader checks its first scans again, reads its fields again where
    // the last start went raw-only, and knows no live contact; the numbers of strokes and scans
    // run on across the starts of the reader within this start of the application (R12 of the
    // build's repair; SESSION.md, `contact`).
    if let Ok(mut scans) = SCANS.lock()
        && let Some(scans) = scans.as_mut()
    {
        scans.checked.clear();
        scans.raw_only = false;
        scans.strokes.clear();
        scans.touching.clear();
        scans.recent.clear();
    }
    crate::force::forget();
    RUNNING.store(true, Ordering::SeqCst);
}

fn stop() {
    if !RUNNING.swap(false, Ordering::SeqCst) {
        return;
    }
    crate::force::forget();
    // A rehearsal opened no framework and has nothing of it to stop (`start`).
    if crate::run::rehearsal() {
        log::put("event", fields! {"name" => "reader_stopped", "status" => 0, "played" => 1});
        stream::send(json!({"type": "reader", "running": false}));
        return;
    }
    let Ok(fw) = framework() else {
        return;
    };
    let device = DEVICE.lock().ok().and_then(|held| held.as_ref().map(|h| h.0));
    if let Some(device) = device {
        // SAFETY: the device and the callback registered on it at the start.
        let status = unsafe {
            (fw.unregister)(device, on_scan);
            (fw.stop)(device)
        };
        log::put("event", fields! {"name" => "reader_stopped", "status" => status});
    }
    stream::send(json!({"type": "reader", "running": false}));
}
