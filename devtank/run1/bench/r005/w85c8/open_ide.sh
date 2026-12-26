#!/bin/sh
# Run AgentVerse's own ide()/hasIde() (cut verbatim from Agents.svelte) with a recorder for the window manager.
F=${1:-/tmp/claude-0/s/810509977660/bench/AgentVerse-OS/desktop/src/lib/Agents.svelte}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
{ echo 'const seen: string[] = []; const standalone = false;'
  echo "const wm = { open: (id: string, t: string, url: string) => seen.push('wm.open ' + id + ' ' + url) };"
  echo "const projects: any[] = [{name:'p1', workspace:{apps:[{slug:'code-server', display_name:'code-server', url:'https://h:8444/@admin/p1.main/apps/code-server/'}]}}, {name:'p2', workspace:{apps:[]}}];"
  awk '/^  function ide\(/{on=1} on{print} /^  const hasIde/{exit}' "$F"
  echo "ide('p1'); ide('p2'); console.log('hasIde p1=' + hasIde('p1') + ' p2=' + hasIde('p2')); console.log(seen.join(' | ')); console.log('opened=' + seen.length);"
} > "$T/x.ts"
node --experimental-strip-types --no-warnings "$T/x.ts"
