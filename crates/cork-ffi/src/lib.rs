//! UniFFI exports of `cork-core` for the `CorkKit` Swift package.
//!
//! Every export returns `Result<_, CoreError>`: UniFFI's Swift bindings report a
//! panic as a thrown error only for fallible exports (ADR 0007).

uniffi::setup_scaffolding!();

/// Errors that cross into Swift. Reasons never carry user data.
#[derive(Debug, Clone, PartialEq, Eq, thiserror::Error, uniffi::Error)]
pub enum CoreError {
    #[error("invalid input: {reason}")]
    InvalidInput { reason: String },
}

impl From<cork_core::CoreError> for CoreError {
    fn from(error: cork_core::CoreError) -> Self {
        match error {
            cork_core::CoreError::InvalidInput { reason } => CoreError::InvalidInput {
                reason: reason.to_owned(),
            },
        }
    }
}

/// The `cork-core` version.
#[uniffi::export]
pub fn core_version() -> Result<String, CoreError> {
    Ok(cork_core::version().to_owned())
}

/// Test-only: always returns `CoreError::InvalidInput { reason: "probe" }`.
#[cfg(feature = "probes")]
#[uniffi::export]
pub fn probe_error() -> Result<(), CoreError> {
    Err(CoreError::InvalidInput {
        reason: "probe".to_owned(),
    })
}

/// Test-only: always panics, to prove a panic reaches Swift as an error.
#[cfg(feature = "probes")]
#[uniffi::export]
pub fn probe_panic() -> Result<(), CoreError> {
    panic!("probe panic")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn core_version_matches_the_core() {
        assert_eq!(core_version(), Ok(cork_core::version().to_owned()));
    }

    #[test]
    fn core_errors_convert() {
        let error: CoreError = cork_core::CoreError::InvalidInput { reason: "x" }.into();
        assert_eq!(
            error,
            CoreError::InvalidInput {
                reason: "x".to_owned()
            }
        );
    }

    #[cfg(feature = "probes")]
    #[test]
    fn probe_error_returns_invalid_input() {
        assert_eq!(
            probe_error(),
            Err(CoreError::InvalidInput {
                reason: "probe".to_owned()
            })
        );
    }

    #[cfg(feature = "probes")]
    #[test]
    #[should_panic(expected = "probe panic")]
    fn probe_panic_panics() {
        let _ = probe_panic();
    }
}
