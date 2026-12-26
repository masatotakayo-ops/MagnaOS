"""Cut agentd's home() and resolve() out of the pinned source, verbatim, and wrap them in main()."""
import re, sys
src = open(sys.argv[1] + "/agentd/src/fs.rs").read()
def cut(name):
    m = re.search(r"^(?:pub )?fn %s\(.*?(?:\}\s*$)" % name, src, re.M)
    if m and m.group(0).count("{") == m.group(0).count("}"):
        return m.group(0)
    return re.search(r"^(?:pub )?fn %s\(.*?^\}" % name, src, re.M | re.S).group(0)
print("use std::path::{Component, PathBuf};\n#[derive(Debug)] #[allow(dead_code)] pub enum ApiError { BadRequest(String) }")
print(cut("home")); print(cut("resolve"))
print('fn main() { match resolve(&std::env::args().nth(1).unwrap()) { Ok(p) => println!("{}", p.display()), Err(e) => println!("{e:?}") } }')
