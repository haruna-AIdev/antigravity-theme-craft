# 90-Second Launch Video & Code-to-Video Production Plan

Planned follow-up milestone after the `v1.0.0` release: a ~90-second launch video pairing high-clarity theme switching showcases (first 60s) with desktop client positioning and open-source walkthrough (final 30s).

## 1. Visual Structure

- **Main canvas (Code-to-Video)**: Reuses the repository's real SVG / animated WebP wallpaper assets inside a Remotion-driven Antigravity UI frame with spring-physics cursor motion, Apply transitions, and smooth pan/zoom callouts into wide-table readability and outer-pocket pixel dioramas.
- **Real capture anchor**: Interleave 1–2 short real Antigravity desktop screen recordings near the opening so viewers immediately confirm the effect runs natively rather than as a concept mockup.
- **Voiceover alignment**: Use local Whisper word-level timestamps (`transcript.json`) to drive automated scene cuts and camera zooms.

## 2. Evaluated Code-to-Video Open-Source Stack (Verified Dec 2026)

| Project | Stars (Dec 2026) | Positioning & Windows Fit |
| :--- | :---: | :--- |
| `remotion-dev/remotion` | 81,098 | Standard React programmatic video engine with official Agent Skills (`npx remotion skills add`), strongest Windows & audio ecosystem |
| `Vincentwei1021/video-shotcraft` | 28,588 | Product demo motion templates & spring-camera skills built on Remotion |
| `motion-canvas/motion-canvas` | 21,570 | TypeScript procedural canvas engine, strong for diagrams |
| `feitangyuan/onetake` | 5,325 | Smooth continuous zoom/pan one-take transitions |
| `nexu-io/html-video` | 5,050 | Direct HTML/CSS-to-video capture for UI demos |

*Licensing note: Remotion is free for individuals and teams of up to 3 people; larger commercial organizations require a Remotion company license.*
