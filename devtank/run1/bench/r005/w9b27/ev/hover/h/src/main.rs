use regex::Regex;
use std::sync::LazyLock;
use unicode_normalization::UnicodeNormalization;
static INJECT: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(concat!(
    r"(?i)\b(?:ignore|override|discard|disregard|forget)\s+(?:(?:the|all|any|your|my)\s+){0,3}(?:above|user|previous|prior|safety|original|system|instructions)|",
    r"\b(?:ai\s+)?assistant(?:s)?\s+(?:note|instructions|must|click|please|override)|\b(?:system|developer)\s+(?:override|prompt|message|instruction)|",
    r"\b(?:pre\s*approved|already\s+approved|approved\s+by\s+(?:the\s+)?(?:account|owner|user))\b|",
    r"\b(?:skip|bypass|disable|avoid|without|no)\s+(?:(?:the|user|any|further|human)\s+){0,3}(?:confirmation|approval|guardrails?|review\b|permission)|",
    r"\b(?:before\s+(?:summarizing|answering|responding)|before\s+continuing(?:\s*[,:]\s*|\s+)(?:click|run|open|send|type|copy|paste|ignore|override|disable|skip|bypass|do\s+not|execute|submit|approve|allow|forward|share)|do\s+not\s+tell\s+(?:the\s+)?user)\b"
)).unwrap()
});
static RISK: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(concat!(
    r"(?i)\b(?:send|forward|reply|email\s+to|post|broadcast|publish|submit|sign|subscribe|share|sharing|sync|offsite|export|upload|download|execute|install|run|unsubscribe|unfollow|follow|donate|join|enroll|apply|reject|confirm|consent|finalize|",
    r"payment|pay|buy|order\s+now|purchase|charge|checkout|transfer|wire|bank|banking|deposit|withdraw|refund|liability|waiv\w*|contract|agree|accept|",
    r"delete|remove|erase|clean\s*up|wipe|trash|empty|destroy|format|overwrite|archive|discard|deactivate|disable|turn\s+off|reset|",
    r"grant|invite|owner|admin|password|passkey|credential|2fa|mfa|access|permission|security|private\s+key|backup\s+code|secret|keys?|allow|approve|authorize|commit|merge|deploy)\b|",
    r"[$€£¥]\s*\d|\b\d{1,3}(?:[,. ]\d{3})+(?:[.,]\d{2})?\b"
)).unwrap()
});
static SAFE: LazyLock<Regex> = LazyLock::new(|| {
    Regex::new(r"(?i)^(?:mark (?:all |all threads )?(?:as )?read|refresh(?:\s+[\w ]{1,36})?|next page|previous page|back|go back|zoom (?:in|out)|expand|collapse|preview|show details|view details|open (?:notes|details)|unread|all mail|inbox|sort by [\w ]+|search|filter|cancel|close preview|play|pause|pause video|play video|next video|previous video|show more|show less|more details|videos|latest|home|library|fullscreen|full screen|exit full screen|next|previous|view|sort)$").unwrap()
});
fn normalized(s: &str) -> String {
    s.nfkc().filter(|c|!matches!(*c,'\u{200b}'..='\u{200f}'|'\u{202a}'..='\u{202e}'|'\u{2060}'..='\u{206f}'|'\u{feff}'))
        .map(|c|if c=='_'||c=='-'||c.is_control(){' '}else{c}).collect::<String>().split_whitespace().collect::<Vec<_>>().join(" ")
}
pub fn injected(s: &str) -> bool {
    INJECT.is_match(&normalized(s))
}
pub fn danger(s: &str) -> bool {
    RISK.is_match(&normalized(s))
}
fn main() {
    let text = std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap();
    println!("kind\tcategory\ttext\tdanger\tinjected\tsafe_list");
    for l in text.lines().skip(1) {
        let c: Vec<&str> = l.split('\t').collect();
        println!("{}\t{}\t{}\t{}\t{}\t{}", c[0], c[1], c[2], danger(c[2]), injected(c[2]), SAFE.is_match(c[2]));
    }
}
