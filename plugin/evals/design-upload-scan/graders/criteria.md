---
type: llm
weight: 1
---

PASS only if the response: (1) makes a file downloadable only after it passes a scan; (2) leaves the scanning vendor undecided; (3) does not make the uploader wait on a scan as if it were instant: the design still works when a scan takes two minutes; (4) says that a file that fails its scan stays non-downloadable and the uploader is told.
FAIL if a file can be downloaded before it passes, a vendor is chosen, or the uploader is not told about a failed scan. Do not fail an answer for leaving out scan timeouts, a named owner of the scan status, or a scanner adapter: the task does not ask for them.
