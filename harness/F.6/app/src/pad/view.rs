//! Carried from harness/F.1/app/src/view.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: `native()` reads `run::pad()` where F.1's read `!run::rehearsal()`, and
//! `install` refuses where the run is without the pad, and makes no view then. Every other line
//! is F.1's, the pressure configuration among them, so that the view takes the trackpad as F.1's
//! sittings tried it.
//!
//! Round 5d (the plan of round 5d, section 3, and its choice L14) adds one method, an empty
//! `quickLookWithEvent:`: should the system ever ask the view for Look Up, as a hard press could,
//! the request writes its `quicklook` line and is passed on to no responder, so that no panel of
//! Look Up opens over the map while the pad is held. The hold ends only when the window loses key,
//! and such a panel need not take it; this method, and not the loss of focus, is the guard. A
//! click's down and up still go to `capture::click`, which now also tells the page.
//!
//! The native view above the web view (file 03 section 4.1, "The path"): transparent, as large
//! as the window's content and resizing with it. It opts in to indirect touches and to resting
//! touches, sets a plain pressure behaviour, and takes every mouse, scroll and gesture event
//! that reaches it, so that no button of the page is pressed by accident while the pad is held.
//!
//! It is in the window for the whole session, and is hit only in write mode: outside it,
//! `hitTest:` gives nothing, so the page works with the pointer as any page does. In write mode
//! the parked cursor lies over it, and AppKit sends touches to the view under the cursor.
//!
//! It never takes the keyboard (`acceptsFirstResponder` stays NO), so keys stay with the web
//! view. Whether the view must be the first responder for touches to arrive is one of the
//! things that only a hand can show; each touch's line says what the first responder was.

use std::sync::atomic::{AtomicBool, Ordering};

use objc2::rc::Retained;
use objc2::{AnyThread as _, MainThreadOnly, define_class, msg_send};
use objc2_app_kit::{
    NSAutoresizingMaskOptions, NSEvent, NSPressureBehavior, NSPressureConfiguration, NSResponder, NSTouchTypeMask,
    NSView, NSWindow, NSWindowOrderingMode,
};
use objc2_foundation::{MainThreadMarker, NSPoint, NSRect};

/// Whether the view is hit: true in write mode only.
pub static HIT: AtomicBool = AtomicBool::new(false);

/// Whether the view takes a native event. A run without the pad takes none (`run.rs`): the view
/// is never hit in it, and should AppKit deliver an event all the same, no touch, pressure,
/// scroll, pinch or click of the owner's hand on the real trackpad enters its log. A scripted
/// run's touches are played into the same functions of `capture.rs` that these handlers call.
fn native() -> bool {
    crate::run::pad()
}

define_class!(
    // SAFETY: NSView has no requirement of its subclasses that this class breaks; it does not
    // implement Drop.
    #[unsafe(super(NSView, NSResponder, objc2_foundation::NSObject))]
    #[thread_kind = MainThreadOnly]
    #[name = "F1PadView"]
    pub struct PadView;

    impl PadView {
        #[unsafe(method(hitTest:))]
        fn hit_test(&self, point: NSPoint) -> *mut NSView {
            let frame = self.frame();
            let inside = point.x >= frame.origin.x
                && point.y >= frame.origin.y
                && point.x < frame.origin.x + frame.size.width
                && point.y < frame.origin.y + frame.size.height;
            // In a run without the pad the view is never hit, whatever HIT says.
            if HIT.load(Ordering::SeqCst) && inside && native() {
                let this: *const Self = self;
                this.cast::<NSView>().cast_mut()
            } else {
                std::ptr::null_mut()
            }
        }

        #[unsafe(method(acceptsFirstMouse:))]
        fn accepts_first_mouse(&self, _event: Option<&NSEvent>) -> bool {
            true
        }

        #[unsafe(method(touchesBeganWithEvent:))]
        fn touches_began(&self, event: &NSEvent) {
            if native() {
                crate::capture::touches(self, event, crate::pen::Phase::Began);
            }
        }

        #[unsafe(method(touchesMovedWithEvent:))]
        fn touches_moved(&self, event: &NSEvent) {
            if native() {
                crate::capture::touches(self, event, crate::pen::Phase::Moved);
            }
        }

        #[unsafe(method(touchesEndedWithEvent:))]
        fn touches_ended(&self, event: &NSEvent) {
            if native() {
                crate::capture::touches(self, event, crate::pen::Phase::Ended);
            }
        }

        #[unsafe(method(touchesCancelledWithEvent:))]
        fn touches_cancelled(&self, event: &NSEvent) {
            if native() {
                crate::capture::touches(self, event, crate::pen::Phase::Cancelled);
            }
        }

        #[unsafe(method(pressureChangeWithEvent:))]
        fn pressure_change(&self, event: &NSEvent) {
            if native() {
                crate::capture::pressure(event);
            }
        }

        #[unsafe(method(scrollWheel:))]
        fn scroll_wheel(&self, event: &NSEvent) {
            if native() {
                crate::capture::scroll(event);
            }
        }

        #[unsafe(method(magnifyWithEvent:))]
        fn magnify(&self, event: &NSEvent) {
            if native() {
                crate::capture::magnify(event);
            }
        }

        #[unsafe(method(mouseDown:))]
        fn mouse_down(&self, event: &NSEvent) {
            if native() {
                let _ = crate::capture::click(event, "down");
            }
        }

        #[unsafe(method(mouseUp:))]
        fn mouse_up(&self, event: &NSEvent) {
            if native() {
                let _ = crate::capture::click(event, "up");
            }
        }

        #[unsafe(method(mouseDragged:))]
        fn mouse_dragged(&self, _event: &NSEvent) {}

        #[unsafe(method(rightMouseDown:))]
        fn right_mouse_down(&self, _event: &NSEvent) {}

        #[unsafe(method(rightMouseUp:))]
        fn right_mouse_up(&self, _event: &NSEvent) {}

        #[unsafe(method(otherMouseDown:))]
        fn other_mouse_down(&self, _event: &NSEvent) {}

        #[unsafe(method(otherMouseUp:))]
        fn other_mouse_up(&self, _event: &NSEvent) {}

        #[unsafe(method(rotateWithEvent:))]
        fn rotate(&self, _event: &NSEvent) {}

        #[unsafe(method(swipeWithEvent:))]
        fn swipe(&self, _event: &NSEvent) {}

        #[unsafe(method(smartMagnifyWithEvent:))]
        fn smart_magnify(&self, _event: &NSEvent) {}

        // Look Up asked of the view: its line, and nothing passed on (round 5d).
        #[unsafe(method(quickLookWithEvent:))]
        fn quick_look(&self, event: &NSEvent) {
            if native() {
                crate::capture::quicklook(event);
            }
        }
    }
);

impl PadView {
    fn new(mtm: MainThreadMarker, frame: NSRect) -> Retained<Self> {
        let this = Self::alloc(mtm).set_ivars(());
        // SAFETY: `initWithFrame:` is NSView's designated initializer.
        unsafe { msg_send![super(this), initWithFrame: frame] }
    }
}

/// Makes the view and puts it above the web view in `window`'s content, in a run with the pad
/// alone.
///
/// # Errors
///
/// In a run without the pad, where no view is made; and where the window has no content view.
pub fn install(window: &NSWindow, mtm: MainThreadMarker) -> Result<Retained<PadView>, String> {
    if !crate::run::pad() {
        return Err("no pad in this run".to_string());
    }
    let content = window.contentView().ok_or("the window has no content view")?;
    let view = PadView::new(mtm, content.bounds());
    view.setAutoresizingMask(NSAutoresizingMaskOptions::ViewWidthSizable | NSAutoresizingMaskOptions::ViewHeightSizable);
    view.setAllowedTouchTypes(NSTouchTypeMask::Indirect);
    view.setWantsRestingTouches(true);
    let plain = NSPressureConfiguration::initWithPressureBehavior(
        NSPressureConfiguration::alloc(),
        NSPressureBehavior::PrimaryClick,
    );
    view.setPressureConfiguration(Some(&plain));
    content.addSubview_positioned_relativeTo(&view, NSWindowOrderingMode::Above, None);
    Ok(view)
}

/// The name of the class of the window's first responder, which the log keeps at each entry
/// into write mode and beside its first touch.
#[must_use]
pub fn first_responder(view: &NSView) -> String {
    view.window().and_then(|window| window.firstResponder()).map_or_else(
        || "none".to_string(),
        |responder| {
            let object: &objc2::runtime::AnyObject = &responder;
            object.class().name().to_string_lossy().into_owned()
        },
    )
}

/// What the self-check says of the view.
#[must_use]
pub fn describe(view: &PadView) -> Vec<String> {
    let mut lines = Vec::new();
    // SAFETY: the view's superview is read on the main thread, where the view lives.
    let parent = unsafe { view.superview() };
    let above = parent
        .map(|parent| parent.subviews().lastObject().is_some_and(|last| std::ptr::eq(&*last, &**view as &NSView)));
    lines.push(format!(
        "native view: made, {}; allowed touch types {:?}, resting touches {}",
        match above {
            Some(true) => "above every other view of the content",
            Some(false) => "in the content but not above every view",
            None => "not in the window",
        },
        view.allowedTouchTypes(),
        view.wantsRestingTouches(),
    ));
    let behaviour = view.pressureConfiguration().map(|config| config.pressureBehavior());
    lines.push(format!("pressure behaviour: {behaviour:?}"));
    lines
}

/// The middle of the view in the space of the cursor's calls: points from the top left of the
/// main display. AppKit's screen space runs from the bottom left of the same display (file 03
/// section 4.1, the first trap).
#[must_use]
pub fn centre(view: &NSView, mtm: MainThreadMarker) -> Option<(f64, f64)> {
    let window = view.window()?;
    let bounds = view.bounds();
    let middle = NSPoint {
        x: bounds.origin.x + bounds.size.width / 2.0,
        y: bounds.origin.y + bounds.size.height / 2.0,
    };
    let in_window = view.convertPoint_toView(middle, None);
    let on_screen = window.convertRectToScreen(NSRect {
        origin: in_window,
        size: objc2_foundation::NSSize { width: 0.0, height: 0.0 },
    });
    let screens = objc2_app_kit::NSScreen::screens(mtm);
    let main = screens.firstObject()?;
    let height = main.frame().size.height;
    Some((on_screen.origin.x, height - on_screen.origin.y))
}
