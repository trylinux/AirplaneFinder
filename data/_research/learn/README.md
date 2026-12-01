# Learn profile research trail (Nov 2026)

How the 81 profiles in data/learn/ were produced and checked.

- WRITING_BRIEF.md: the rules every profile was written to (two paragraphs, sourced
  sentences, allowed registry sources, voice and spelling).
- <slug>.evidence.md: written by the researcher for each of the 69 second-wave profiles;
  each claim with its citation number and a short quote from the page. The first 12
  (MiG-21, UH-1, F-104, T-33, F-86, F-4, C-47, F-84, MiG-17, AH-1, MiG-23, F-5) were
  researched by hand and have no evidence file.
- VERIFY_BRIEF.md and <slug>.verify.json: an independent check of all 81 by agents that
  did not write them, re-reading every cited page sentence by sentence. 35 findings
  (wrong, unsupported or overstated sentences) were fixed in the profiles; the
  replacement text is in each finding's "fix".
- check_profile.py: the format checker (paragraphs, length, markers, allowed sources,
  no dashes, banned stock phrases). Note: six profiles run 151-157 words after
  corrections, over the checker's 150 ceiling; accepted.

Evidence quotes were gathered through a web-fetch tool that returns an extract, not raw
HTML, so treat them as strong pointers to the page text rather than byte-exact copies.
