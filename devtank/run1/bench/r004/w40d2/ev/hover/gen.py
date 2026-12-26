# Copies Hover's regex statics and matcher functions verbatim out of guard.rs into h/src/main.rs
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
def block(start, end):
    i = src.index(start); j = src.index(end, i) + len(end); return src[i:j]
parts = [block(f"static {n}: LazyLock<Regex>", "\n});") for n in ("INJECT", "RISK", "SAFE")]
parts += [block(f"{p}fn {n}(", "\n}") for p, n in (("", "normalized"), ("pub ", "injected"), ("pub ", "danger"))]
main = '''
fn main() {
    let text = std::fs::read_to_string(std::env::args().nth(1).unwrap()).unwrap();
    println!("kind\\tcategory\\ttext\\tdanger\\tinjected\\tsafe_list");
    for l in text.lines().skip(1) {
        let c: Vec<&str> = l.split('\\t').collect();
        println!("{}\\t{}\\t{}\\t{}\\t{}\\t{}", c[0], c[1], c[2], danger(c[2]), injected(c[2]), SAFE.is_match(c[2]));
    }
}
'''
open('h/src/main.rs', 'w', encoding='utf-8').write("use regex::Regex;\nuse std::sync::LazyLock;\nuse unicode_normalization::UnicodeNormalization;\n" + "\n".join(parts) + main)
