# Learning repair implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Teach a defensible ISP diagnosis through a worked, measured black-level case and connected fundamental principles.

**Architecture:** Extend the existing learning document and add a standalone reproducibility script plus generated evidence. Clarify existing UI copy and add a direct lesson entrance. No new pipeline behavior or dependencies.

**Tech Stack:** Existing Python/NumPy/Matplotlib, Markdown, buildless HTML/CSS.

**Spec:** [Learning repair](../specs/2026-12-25-learning-repair-design.md).

## Global constraints

Use real bundled captures. Keep intensity groups fixed. Preserve signed intermediate values. State measurement domains and calibration limits. Do not use spatial scene variation as sensor noise. Execution remains inline under the existing implementation authorization.

## Review focus

- Sign and units of the residual black-error control match the core.
- Relative changes use fixed original groups and do not imply calibration accuracy.
- The RGB offset identity is scoped to the linear, unfiltered configuration.
- Digital gain is distinguished from collecting more photons or changing sensor analogue gain.
- The rendered Markdown, anchors and figure remain usable on narrow screens.

## Task 1: Worked evidence and explanation

**Files:** `scripts/black_level_case.py`, `reports/black-level-case.json`, `reports/black-level-case.png`, `docs/learning.md`.

- [x] Reproduce measured fixed-band means and verify actual normalized differences against -0.002, RGB offset against -0.002 * 4 * CCM @ as-shot gains, and digital exposure against multiplication by 1.2.
- [x] Save source/payload hashes, configurations, results and limits with the figure.
- [x] Write the self-contained lesson: model, prediction, measurement, explanation, diagnostic rule, limits, exercise with revealed reasoning, and further takeaways.
- [x] Inspect the figure and verify the numerical claims directly from saved evidence. No new pipeline behavior requires additional unit tests.

## Task 2: Connect and publish

**Files:** `web/index.html`, `web/app.js`, `web/styles.css`, `README.md`.

- [x] Add a prominent lesson link and clarify the existing residual-black control; keep current settings and schema compatible.
- [x] Build and check local links, lesson anchors, responsive rendering, and unchanged workbench startup.
- [x] Obtain one independent review limited to the new scientific explanation and evidence; resolve material issues once.
- [x] Commit, publish the existing public Site, verify the live lesson, and hand off the useful takeaway directly in chat.

## Completion evidence

- Measured lesson reproduced from clean source revision `32e1177b19fd2e276340cbcb0e782caed1f9da88`; exact implementation and payload hashes are in the report.
- Maximum RGB offset-model error across three cameras: `3.66720542821497e-15`; digital-gain model error: zero.
- Site build, 43 local links, 18 real RAW bundles, eight internal anchors, six existing Node tests, desktop/mobile rendering and workbench startup verified.
- One independent scientific review: no Critical or Important issues. Corrected the Minor caveat: the bilateral filter preserves constant shifts despite being nonlinear.
- Published version 2 to the existing public Site. Native deployment succeeded; live lesson content and its corrected filter caveat verified.
- [Live worked lesson](https://sungbeen-camera-isp-lab.junsb090.chatgpt.site/docs/learning.html).
