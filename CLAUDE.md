# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Architecture

`plugin/markdown-preview.vim` registers Vim commands and selects Python 3 when available, otherwise Python 2. `pythonx/markdown_preview.py` reads `vim.current.buffer`, renders Markdown with the bundled Mistune 0.8.3 module, assembles resource links, writes `tmp.html` in the current working directory, and asks the browser to open it. The Vim wrapper later removes that file.

`resources/` contains styles and browser libraries. `g:PluginDir` overrides the resource root; otherwise the Python helper derives a legacy Vim/Neovim bundle path. `TEST.md` is a manual rendering sample, not the automated test suite. Do not silently replace the bundled renderer or browser assets while fixing unrelated code.

## Tests

There is no build step. From the repository root:

```sh
python3 -B pythonx/tests/test_main.py
python3 -B pythonx/tests/test_main.py PreviewTests.test_buffer_renders_markdown
git diff --check
```

The suite uses standard-library `unittest`, loads the bundled renderer, stubs Vim, and mocks browser opening. Preview files live in disposable directories that the tests remove. No pip dependencies, running Vim, or browser installation are needed for these checks.

`.github/workflows/ci.yml` runs the full suite on pushes, pull requests, and manual dispatch with Ubuntu and Python 3.12. It uses read-only repository permissions and installs no test dependencies.

The legacy `.travis.yml` invokes `python ./pythonx/tests/test_main.py` on Python 2.7.10. Keep test syntax compatible with that entry point, but do not claim Python 2 or Vim integration was checked unless actually run. Automated tests do not establish browser rendering fidelity.

## Runtime cautions

Manual preview requires Vim with `+python` or `+python3`. The preview path is the fixed name `tmp.html`; use a disposable directory so existing user files cannot be overwritten or removed. Buffer HTML is deliberately preserved, so preview only trusted sample content. Read `.github/CONTRIBUTING.md` before feature changes; it requires an enhancement issue first.
