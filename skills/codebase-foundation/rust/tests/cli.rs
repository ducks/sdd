use std::io::Write;
use std::process::{Command, Stdio};

fn run(args: &[&str], input: &[u8]) -> std::process::Output {
    let mut child = Command::new(env!("CARGO_BIN_EXE_rust-foundation"))
        .args(args)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(input).unwrap();
    child.wait_with_output().unwrap()
}

#[test]
fn cli_summarizes_synthetic_demo() {
    let output = run(&[], include_bytes!("../data/demo.txt"));
    assert!(output.status.success());
    assert_eq!(output.stdout, b"count=4 total=42\n");
    assert!(output.stderr.is_empty());
}

#[test]
fn cli_reports_version_and_usage() {
    let output = run(&["--version"], b"");
    assert!(output.status.success());
    assert_eq!(
        String::from_utf8(output.stdout).unwrap().trim(),
        env!("CARGO_PKG_VERSION")
    );
    let help = run(&["--help"], b"");
    assert!(help.status.success());
    assert!(String::from_utf8(help.stdout).unwrap().contains("stdin"));
    assert_eq!(run(&["unexpected"], b"").status.code(), Some(2));
}

#[test]
fn cli_failure_never_prints_partial_success() {
    for input in ["3\ninvalid\n".to_owned(), format!("{}\n1\n", i64::MAX)] {
        let output = run(&[], input.as_bytes());
        assert_eq!(output.status.code(), Some(2));
        assert!(output.stdout.is_empty());
        assert!(
            String::from_utf8(output.stderr)
                .unwrap()
                .contains("line 2:")
        );
    }
}
