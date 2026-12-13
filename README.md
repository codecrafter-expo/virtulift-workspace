# scheduler-state

The live publishing queue for celeste-social-scheduler.

This branch is written by .github/workflows/instagram-publisher.yml
on main, and is the single source of truth for what has and has not
been posted. Its commits are the publishing log: each one is a run
that put something out.

It is an orphan branch on purpose -- it shares no history with main
and must never be merged into it.

Do not edit it by hand while the workflow is enabled. To take
publishing back to the laptop, run tools_remote_cutover.py --rollback,
which copies this file back down before re-enabling the local task.
