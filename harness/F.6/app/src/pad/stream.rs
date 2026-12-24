//! Carried whole from harness/F.1/app/src/stream.rs at commit 9517b3a (the plan of round 5b, section 5).
//!
//! The one Tauri channel from the application to the page (file 03 section 3.1, `pad_stream`):
//! the touches for drawing and lighting, and what the page is to know of write mode, the
//! reader and the keys. The page draws and asks; the application decides and logs.

use std::sync::Mutex;

use serde_json::Value;
use tauri::ipc::Channel;

static STREAM: Mutex<Option<Channel<Value>>> = Mutex::new(None);

/// Keeps the channel the page opened, in place of any before it.
pub fn open(channel: Channel<Value>) {
    if let Ok(mut held) = STREAM.lock() {
        *held = Some(channel);
    }
}

/// Sends one message to the page, if it has opened the channel.
pub fn send(message: Value) {
    let channel = STREAM.lock().ok().and_then(|held| held.clone());
    if let Some(channel) = channel {
        let _ = channel.send(message);
    }
}
