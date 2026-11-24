use std::io;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.as_slice() {
        [arg] if arg == "--version" => println!("{}", env!("CARGO_PKG_VERSION")),
        [arg] if arg == "--help" => println!(
            "usage: rust-foundation [--help|--version]\nRead signed integers from stdin; print count and total."
        ),
        [] => match rust_foundation::summarize(io::stdin().lock()) {
            Ok(summary) => println!("count={} total={}", summary.count, summary.total),
            Err(error) => {
                eprintln!("{error}");
                std::process::exit(2);
            }
        },
        _ => {
            eprintln!("usage: rust-foundation [--help|--version]");
            std::process::exit(2);
        }
    }
}
