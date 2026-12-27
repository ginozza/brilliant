# Technical Evaluation

Primary sources consulted on December 27, 2026. Recommendations are by Brilliant.

## Engineering Intelligence

| Goal | Maintainer evidence | Selection criteria |
|---|---|---|
| Orientation | [Aider Repo Map](https://aider.chat/docs/repomap.html), [Repomix](https://github.com/yamadashy/repomix) | Prefer a symbol index over bundling entire source trees. Check for secrets before packaging. |
| Syntax queries | [Tree-sitter](https://github.com/tree-sitter/tree-sitter), [ast-grep](https://github.com/ast-grep/ast-grep) | Incremental parser for indexing and structural search for patterns. Verify edits with per-language tests. |
| Type resolution | [LSP](https://microsoft.github.io/language-server-protocol/) | Requires a language server. Useful when symbol names are ambiguous. |
| Dependency tracing | [GitNexus](https://github.com/abhigyanpatwari/GitNexus), [Graphify](https://github.com/Graphify-Labs/graphify), [GraphRAG](https://github.com/microsoft/graphrag) | Test on large repositories. Rebuild on revision changes, isolate indexes, and measure retrieval with known questions. Fall back to semantic similarity only when text search fails. |
| Defensive quality & security | [CodeQL](https://codeql.github.com/docs/), [Semgrep](https://github.com/semgrep/semgrep), [Gitleaks](https://github.com/gitleaks/gitleaks), [Trivy](https://github.com/aquasecurity/trivy) | In first-party CI, separate dataflow analysis, static rules, secret detection, and container dependencies. Review licenses and false positives separately. |
| UI verification | [Playwright](https://github.com/microsoft/playwright) | Test in isolated browsers with private artifacts and no real accounts. For CLIs, assert outputs, exit codes, and files in temporary directories. |

## Audiovisual Production

Generation synthesizes material; composition determines assembly and makes edits repeatable. For composition, use [FFmpeg](https://ffmpeg.org/ffmpeg-filters.html) with scale, mix, and subtitle filters. [Remotion](https://github.com/remotion-dev/remotion) provides parameterized React composition. [MoviePy](https://github.com/Zulko/moviepy) fits Python pipelines, [Manim](https://github.com/ManimCommunity/manim) math animations, [Motion Canvas](https://github.com/motion-canvas/motion-canvas) 2D sequences, and [Blender](https://www.blender.org/about/) lighting, physics, and 3D. Avoid installing every engine; choose based on material, render cost, and format.

[ComfyUI](https://docs.comfy.org/development/comfyui-server/comms_routes) orchestrates inference graphs. Evaluate a specific version of [Wan](https://github.com/Wan-Video/Wan2.1), [LTX-Video](https://github.com/Lightricks/LTX-Video), [HunyuanVideo](https://github.com/Tencent-Hunyuan/HunyuanVideo), or [CogVideoX](https://github.com/zai-org/CogVideo) by available weights, input modality, license, VRAM, resolution, and duration. Compatibility is experimental until the exact graph renders. Review every custom node as executable code. GPU-free alternative: import cleared footage. [Image](https://developers.openai.com/api/docs/guides/image-generation/), [video](https://developers.openai.com/api/docs/guides/video-generation/), and [speech](https://developers.openai.com/api/docs/guides/text-to-speech/) APIs depend on account, availability, data handling, and cost; verify terms before sending material.

For short-form video, record goal, sources, and rights; write hook and CTA; time vertical scenes; import footage and voiceover; denoise and normalize; duck licensed music under narration; and review [Whisper](https://github.com/openai/whisper) transcripts. Require verifiable, specific consent before cloning a voice. Check legibility against UI-covered safe zones, duration, resolution, tracks, and sync before accepting the file. Keep claim substantiation in ads, and add citations and pauses in educational pieces. For series, parameterize a composition and validate each record separately.

Keep publishing under human control. Check permission requirements for [TikTok](https://developers.tiktok.com/doc/content-posting-api-get-started/), [Instagram Reels](https://developers.facebook.com/docs/instagram-platform/content-publishing/), and [YouTube](https://developers.google.com/youtube/v3/docs/videos/insert). For Shorts, compare retention and views by cohort and window with [YouTube Analytics](https://developers.google.com/youtube/analytics). Do not combine rates across platforms without checking their denominators.
