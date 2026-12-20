//! Carried in part from harness/F.1/app/src/mode.rs at commit 9517b3a: in this step of the plan
//! of round 5b (section 7, step 5) only what the channel and the played events need, the handle
//! by which work is sent to the main thread and the time of the last touch. The switch and every
//! way in and out of write mode come with the cursor's one function and its guards (step 6).

use std::sync::OnceLock;
use std::sync::atomic::{AtomicU64, Ordering};

use crate::clock::now_ms;

static LAST_ACTIVITY: AtomicU64 = AtomicU64::new(0);

static APP: OnceLock<tauri::AppHandle> = OnceLock::new();

fn store_f64(cell: &AtomicU64, value: f64) {
    cell.store(value.to_bits(), Ordering::SeqCst);
}

/// Keeps the handle by which other threads ask the main thread to act.
pub fn set_app(app: tauri::AppHandle) {
    let _ = APP.set(app);
}

/// Runs `work` on the main thread; where there is no application, here.
pub fn on_main(work: impl FnOnce() + Send + 'static) {
    match APP.get() {
        Some(app) => {
            let _ = app.run_on_main_thread(work);
        }
        None => work(),
    }
}

/// A touch or a key: write mode's wait for nothing starts again.
pub fn touched() {
    store_f64(&LAST_ACTIVITY, now_ms());
}
