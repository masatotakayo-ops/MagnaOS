# Tauri shell

Run on 26 December 2026. Result: the app built, opened, and showed the AURORA OS Scapes mockup.

Screenshot: `devtank/mac/images/tauri.png`

- Tauri 2.13.1, command line tool 2.13.1, Rust 1.94.1, and Node 22.23.0
- Build time: 126 seconds for a first release build
- App size: 4.4 MB, for Apple silicon only
- Main process memory: 133 MB. The separate web view processes were not measured.

## Steps to repeat
The app source is in `devtank/mac/tauri-shell`. The mockup is not copied there.

1. `cd devtank/mac/tauri-shell`
2. `mkdir -p src && cp ../../run1/bench/spec/mockup.html src/index.html`
3. `npm ci`
4. `npx tauri build --bundles app`
5. `open "src-tauri/target/release/bundle/macos/AURORA Shell.app"`

It started from `npm create tauri-app` with the vanilla template. The sample command and the opener plugin were removed, so the page has no custom native commands.

## Findings
- The mockup loads its fonts from Google Fonts. An offline install needs those fonts bundled.
- The content security policy is off, as in the template. Set one before real use.
- The first seconds show an opening animation, so an early screenshot looks unfinished.

## Not run
- Signing with a developer certificate, notarization, an installer, and an Intel build.
- Clicking through the mockup. Only loading and drawing were checked.
