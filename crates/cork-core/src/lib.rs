//! cork's domain logic. No platform I/O: no files, network, implicit clocks, or
//! Apple frameworks (ADR 0003).

/// Errors the core returns. Reasons are fixed, developer-facing strings and never
/// carry user data (ADR 0004, ADR 0007).
#[derive(Debug, Clone, PartialEq, Eq, thiserror::Error)]
pub enum CoreError {
    #[error("invalid input: {reason}")]
    InvalidInput { reason: &'static str },
}

/// The `cork-core` crate version.
pub fn version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn version_is_the_package_version() {
        assert_eq!(version(), "0.1.0");
    }
}
