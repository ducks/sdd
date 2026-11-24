//! Streaming summaries of signed integers; no persistence or external services.
use std::io::BufRead;

#[derive(Debug, PartialEq, Eq)]
pub struct Summary {
    pub count: u64,
    pub total: i64,
}

/// Empty input is valid; blank lines are ignored. Errors identify the input line.
///
/// ```
/// let summary = rust_foundation::summarize("2\n-1\n".as_bytes()).unwrap();
/// assert_eq!(summary.total, 1);
/// ```
pub fn summarize(input: impl BufRead) -> Result<Summary, String> {
    let mut result = Summary { count: 0, total: 0 };
    for (index, line) in input.lines().enumerate() {
        let number = index + 1;
        let line = line.map_err(|e| format!("line {number}: {e}"))?;
        if line.trim().is_empty() {
            continue;
        }
        let value: i64 = line
            .trim()
            .parse()
            .map_err(|_| format!("line {number}: invalid integer"))?;
        result.total = result
            .total
            .checked_add(value)
            .ok_or_else(|| format!("line {number}: total overflow"))?;
        result.count = result.count.checked_add(1).ok_or("count overflow")?;
    }
    Ok(result)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn handles_empty_signed_and_blank_input() {
        assert_eq!(
            summarize("".as_bytes()).unwrap(),
            Summary { count: 0, total: 0 }
        );
        assert_eq!(
            summarize(" 2\n\n-3\n0\n".as_bytes()).unwrap(),
            Summary {
                count: 3,
                total: -1
            }
        );
    }

    #[test]
    fn errors_include_line_and_reject_overflow() {
        assert_eq!(
            summarize("2\nnope\n".as_bytes()).unwrap_err(),
            "line 2: invalid integer"
        );
        assert_eq!(
            summarize(format!("{}\n1\n", i64::MAX).as_bytes()).unwrap_err(),
            "line 2: total overflow"
        );
        assert!(summarize(format!("{}\n-1\n", i64::MIN).as_bytes()).is_err());
    }

    #[test]
    fn propagates_io_errors() {
        let input = std::io::BufReader::new(&b"\xff"[..]);
        assert!(summarize(input).unwrap_err().starts_with("line 1:"));
    }
}
