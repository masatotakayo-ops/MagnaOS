use std::path::{Component, PathBuf};
#[derive(Debug)] #[allow(dead_code)] pub enum ApiError { BadRequest(String) }
pub fn home() -> PathBuf {
    std::env::var("HOME").map(PathBuf::from).unwrap_or_else(|_| PathBuf::from("/home/coder"))
}
pub fn resolve(p: &str) -> Result<PathBuf, ApiError> {
    let p = p.trim();
    let raw = if p.is_empty() || p == "~" { home() } else if let Some(rest) = p.strip_prefix("~/") { home().join(rest) } else if p.starts_with('/') { PathBuf::from(p) } else { home().join(p) };
    if raw.components().any(|c| matches!(c, Component::ParentDir)) {
        return Err(ApiError::BadRequest("путь с «..» не принимается".into()));
    }
    Ok(raw)
}
fn main() { match resolve(&std::env::args().nth(1).unwrap()) { Ok(p) => println!("{}", p.display()), Err(e) => println!("{e:?}") } }
