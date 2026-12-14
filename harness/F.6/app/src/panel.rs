//! The panel's own size in pixels, read once as the harness starts by a command that only
//! reads, `system_profiler SPDisplaysDataType`, for the `display` line of the session's log
//! (harness/F.6/SESSION.md, P10 of round four). The web view gives the screen in points and
//! the pixel ratio of what is drawn, which on a scaled display is not the panel's: this laptop
//! draws 2,880 by 1,800 for a panel of 2,560 by 1,600, so a drawn pixel is 0.889 of a panel's.
//!
//! The report has a block for each display, with a line `Resolution: <w> x <h>`, followed on
//! some by words, and a line `Main Display: Yes` for the main one. The main display's size is
//! taken, and otherwise the first display's. A size that cannot be read is 0 by 0.

use std::process::Command;

use serde::Serialize;

/// The panel's size in pixels, 0 by 0 where it could not be read.
#[derive(Serialize, Clone, Copy, Default, Debug, PartialEq, Eq)]
pub struct Panel {
    pub width: u32,
    pub height: u32,
}

impl Panel {
    /// Reads it, now.
    pub fn read() -> Self {
        Command::new("/usr/sbin/system_profiler")
            .arg("SPDisplaysDataType")
            .output()
            .ok()
            .filter(|done| done.status.success())
            .map(|done| Self::from_report(&String::from_utf8_lossy(&done.stdout)))
            .unwrap_or_default()
    }

    /// The main display's size in the report, or the first display's.
    fn from_report(text: &str) -> Self {
        let mut found: Vec<(Self, bool)> = Vec::new();
        for line in text.lines() {
            let line = line.trim();
            if let Some(rest) = line.strip_prefix("Resolution:") {
                if let Some(size) = Self::size(rest) {
                    found.push((size, false));
                }
            } else if line == "Main Display: Yes" {
                if let Some(last) = found.last_mut() {
                    last.1 = true;
                }
            }
        }
        found
            .iter()
            .find(|(_, main)| *main)
            .or_else(|| found.first())
            .map(|(size, _)| *size)
            .unwrap_or_default()
    }

    /// The first two whole numbers of `2560 x 1600 Retina`.
    fn size(text: &str) -> Option<Self> {
        let mut numbers = text
            .split(|c: char| !c.is_ascii_digit())
            .filter(|word| !word.is_empty())
            .map(str::parse::<u32>);
        let width = numbers.next()?.ok()?;
        let height = numbers.next()?.ok()?;
        Some(Self { width, height })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_main_displays_resolution_is_taken() {
        let report = "Graphics/Displays:\n\n    Apple M1:\n\n      Displays:\n        Studio:\n          Resolution: 5120 x 2880 Retina\n          Online: Yes\n        Color LCD:\n          Display Type: Built-In Retina LCD\n          Resolution: 2560 x 1600 Retina\n          Main Display: Yes\n";
        assert_eq!(
            Panel::from_report(report),
            Panel {
                width: 2560,
                height: 1600
            }
        );
    }

    #[test]
    fn the_first_is_taken_where_none_is_main_and_nothing_is_0() {
        let report = "Resolution: 1920 x 1080 (1080p FHD - Full High Definition)\n";
        assert_eq!(
            Panel::from_report(report),
            Panel {
                width: 1920,
                height: 1080
            }
        );
        assert_eq!(Panel::from_report("no display here"), Panel::default());
    }
}
