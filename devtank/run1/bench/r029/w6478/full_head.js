/* Every served window and panel in Arabic, on the live stack (or a test server): no Latin-letter UI string
   (proper names and identifiers below excepted), right to left, no overflow or overlap, at 320, 360, and 1280.
   env BASE, PW, WHO (default omar), VIEWS, ONLY (window ids), MODE=setup (the wizard page, before a workspace), OUT. */
const {chromium}=require('playwright'); const fs=require('fs');
const B=process.env.BASE, PW=process.env.PW, WHO=process.env.WHO||'omar', OUT=process.env.OUT||'/tmp', MODE=process.env.MODE||'';
const VIEWS=(process.env.VIEWS||'tiny,narrow,wide').split(',');
const SIZE={wide:{width:1280,height:800},narrow:{width:360,height:740},tiny:{width:320,height:640}};
/* PROPER NAMES that may stay in Latin letters: products, vendors, models, people, the workspace and its desktops,
   the two agents. Nothing else: not a UI word. */
const NAMES=['AURORA','AgentVerse','Keycloak','LiveKit','Buzz','Ledger-','NOCA','OpenShell','Freefall','Skyfall','Hover','Tauri','Tailscale','MagicDNS','Microsoft Teams','Teams','Zoom','Webex','Microsoft','Google','Outlook','Grafana','Nextcloud','Ollama','Postgres','Redis','Docker','VS Code','Entra ID','Active Directory','NVIDIA','Yield Analyst','Acme Robotics','Omar Haddad','Lena Fischer','Moe Schulz','Ada Byrne','Vic Stone','Omar','Lena','Moe','Ada','Vic','Plant','Finance','Sam','gpt-oss-120b','qwen3-235b','llama-3.3-70b','llama-3.2-3b','nemotron-super','qwen3-8b','stand-in-large','Inter','DejaVu','AI'];
/* IDENTIFIERS: addresses, file names, paths, commands, ids of jobs and decisions, hashes, user names, keys */
const IDS_RE=[/https?:\/\/\S+/g,/\b[\w.+-]+@[\w-]+(\.[\w-]+)+/g,/\b[\w-]+\.(txt|json|md|py|csv|pdf|log|yaml|jsonl|xlsx|docx)\b/gi,/(^|\s)\/[\w\/.-]+/g,/\b[0-9a-f]{8,}\b/g,/\b[JDM]-?\d+\b/g,/\b(omar|lena|moe|ada|vic)\b/g,/\b(yield-analyst|plant-standup|line3|write_file)\b/g,/@[\w-]+/g];
