# Security policy

Do not open a public issue containing credentials, personal data or an unpatched exploitable vulnerability. Use GitHub private vulnerability reporting if the repository owner enables it; otherwise ask the owner for a private reporting channel without including sensitive evidence.

BugHunter-X 0.1.x is an experimental local static-review assistant. Its scope file records a user's authorization attestation; it does not verify legal ownership. Skills are agent instructions, not a security sandbox. Run the toolkit on a stable, trusted local snapshot with OS access controls. Concurrent malicious filesystem changes can race path checks; symlink checks are not a substitute for isolation. Hard links cannot be distinguished from ordinary in-scope files. No live service testing, credential use, exploit execution or automatic remediation is provided.

The scanner omits source excerpts, but reports still contain file paths and scope metadata. Protect reports accordingly. Unsupported formats and skipped areas remain unassessed.
