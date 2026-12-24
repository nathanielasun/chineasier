//! Whether the machine is on mains power and whether Low Power Mode is on, read once as the
//! harness starts, by calls that only read. The sheet for the owner asks for mains power and
//! Low Power Mode off; the harness writes what it read into the session's log, in a line that
//! the form does not list (`power`), and the page's introduction says so where either is not
//! as the sheet asks. The owner may go on all the same.
//!
//! Low Power Mode is Foundation's own reading, `NSProcessInfo.isLowPowerModeEnabled`, from
//! macOS 12. Where that cannot be had it is read from `pmset -g`, whose line `lowpowermode`
//! holds 1 or 0. The power source is read from the first line of `pmset -g batt`, `Now drawing
//! from 'AC Power'` or `'Battery Power'`, since Foundation has no reading of it. A reading that
//! cannot be had is `unknown`.

use std::process::Command;

use serde::Serialize;

/// What was read: each as the line writes it.
#[derive(Serialize, Clone, Copy)]
pub struct Power {
    /// `ac` on mains power, `battery` on the battery, or `unknown`.
    pub source: &'static str,
    /// `1` where Low Power Mode is on, `0` where it is off, or `unknown`.
    pub low_power: &'static str,
    /// Where the reading of Low Power Mode came from: `foundation`, `pmset`, or `none`.
    pub low_power_by: &'static str,
}

impl Power {
    /// Reads both, now.
    pub fn read() -> Self {
        let source = match first_line_of_batt().as_deref() {
            Some(line) if line.contains("'AC Power'") => "ac",
            Some(line) if line.contains("'Battery Power'") => "battery",
            _ => "unknown",
        };
        let (low_power, low_power_by) = match foundation_low_power() {
            Some(on) => (truth(on), "foundation"),
            None => match pmset_low_power() {
                Some(on) => (truth(on), "pmset"),
                None => ("unknown", "none"),
            },
        };
        Self {
            source,
            low_power,
            low_power_by,
        }
    }

    /// The log's line.
    pub fn line(&self) -> String {
        format!(
            "power source={} low_power={} low_power_by={}",
            self.source, self.low_power, self.low_power_by
        )
    }
}

fn truth(on: bool) -> &'static str {
    if on { "1" } else { "0" }
}

/// Foundation's own reading, where this macOS has it (from macOS 12).
#[cfg(target_os = "macos")]
fn foundation_low_power() -> Option<bool> {
    use objc2_foundation::{NSOperatingSystemVersion, NSProcessInfo};
    let info = NSProcessInfo::processInfo();
    let twelve = NSOperatingSystemVersion {
        majorVersion: 12,
        minorVersion: 0,
        patchVersion: 0,
    };
    if !info.isOperatingSystemAtLeastVersion(twelve) {
        return None;
    }
    Some(info.isLowPowerModeEnabled())
}

#[cfg(not(target_os = "macos"))]
fn foundation_low_power() -> Option<bool> {
    None
}

/// What `pmset` prints with `words`, or nothing where it could not be run or failed.
fn pmset(words: &[&str]) -> Option<String> {
    let done = Command::new("/usr/bin/pmset").args(words).output().ok()?;
    if !done.status.success() {
        return None;
    }
    Some(String::from_utf8_lossy(&done.stdout).into_owned())
}

fn first_line_of_batt() -> Option<String> {
    pmset(&["-g", "batt"])?.lines().next().map(str::to_owned)
}

/// The line `lowpowermode 1` or `lowpowermode 0` of `pmset -g`, where it has one.
fn pmset_low_power() -> Option<bool> {
    let text = pmset(&["-g"])?;
    text.lines().find_map(|line| {
        let mut words = line.split_whitespace();
        match (words.next(), words.next()) {
            (Some("lowpowermode"), Some("1")) => Some(true),
            (Some("lowpowermode"), Some("0")) => Some(false),
            _ => None,
        }
    })
}
