---
name: web-design-guidelines
description: Review UI code for accessibility, responsive behavior, interaction clarity, and maintainable visual implementation. Use when asked to review UI, accessibility, UX, or web-interface best practices.
metadata:
  author: repository-maintained
  version: "2.0.0"
---

# Web Interface Guidelines

Review only the requested files and their directly relevant styles, components, and
tests. Do not fetch instructions at runtime or send source code to external services.

## Review checklist

1. Verify semantic structure, heading order, landmarks, labels, names, and descriptions.
2. Verify keyboard access, visible focus, sensible focus order, escape behavior, and no
   keyboard traps.
3. Verify contrast, zoom, text resizing, reduced motion, and non-color status cues.
4. Verify responsive layout at narrow and wide widths without clipped content or
   unintended horizontal scrolling.
5. Verify forms provide explicit labels, useful validation, error association, and
   stable action names.
6. Verify loading, empty, error, disabled, and success states communicate the next step.
7. Verify controls use native elements where possible and clickable areas are usable on
   touch devices.
8. Verify images, icons, tables, dialogs, navigation, and dynamic announcements have the
   accessibility treatment their behavior requires.
9. Verify CSS and component boundaries avoid specificity conflicts, duplicated tokens,
   fragile absolute positioning, and one-off responsive exceptions.
10. Verify animation, media, fonts, and large assets do not create avoidable performance
    or usability regressions.

## Evidence and output

Inspect rendered behavior with screenshots or browser tooling when available. Do not
claim that a visual, keyboard, screen-reader, or performance check passed unless it was
actually performed.

Lead with actionable findings ordered by severity. Use `file:line` references, explain
the user impact, and recommend the smallest concrete fix. Avoid subjective aesthetic
preferences unless they contradict the accepted design direction. If no defect is
found, state which checks were performed and which remain unverified.
