//! The logic of the harness, tried with the system's calls replaced. Each module is taken in
//! by its path and the library is not used, so this executable links no call on the cursor:
//! it can be run on the machine the owner works on (`cargo test --test logic`).

#[path = "../src/start.rs"]
mod start;

mod reading_the_arguments {
    use super::start::{DEFAULT_SESSION, Start, read};

    fn words(line: &str) -> Vec<String> {
        line.split_whitespace().map(str::to_string).collect()
    }

    #[test]
    fn each_flag_alone_is_read_for_what_it_is() {
        assert_eq!(read(&words("--self-check")).start, Start::SelfCheck);
        assert_eq!(
            read(&words("--hold-the-pointer")).start,
            Start::Session { name: DEFAULT_SESSION.to_string() }
        );
        assert_eq!(
            read(&words("--hold-the-pointer --session s-2")).start,
            Start::Session { name: "s-2".to_string() }
        );
    }

    #[test]
    fn the_two_flags_together_are_refused_in_either_order() {
        for line in ["--self-check --hold-the-pointer", "--hold-the-pointer --self-check"] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line}");
        }
    }

    #[test]
    fn plan_counts_only_first_and_reads_the_same_way() {
        for (line, word) in [
            ("--plan --self-check", "self-check"),
            ("--plan --hold-the-pointer", "session"),
            ("--plan --self-check --hold-the-pointer", "refused"),
            ("--plan", "refused"),
        ] {
            let plan = read(&words(line));
            assert!(plan.plan_only, "{line}");
            assert_eq!(plan.start.word(), word, "{line}");
        }
        let late = read(&words("--self-check --plan"));
        assert!(!late.plan_only);
        assert_eq!(late.start.word(), "refused");
    }

    #[test]
    fn anything_else_is_refused() {
        for line in [
            "",
            "--hold-the-pointer --hold-the-pointer",
            "--self-check --session s",
            "--hold-the-pointer --session",
            "--hold-the-pointer --session ../elsewhere",
            "--hold-the-pointer --session -x",
            "--hold",
            "self-check",
        ] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line:?}");
        }
    }
}
