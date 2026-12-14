# Recovery-state assessment

Recovery locking is a heap UI byte (`genesis_ui.recovery`). It must not be cleared by a timer event or by a marker mismatch interpreted as policy.

For a genuine new allocator lifetime, a prior-lifetime UI object must not be dereferenced to read the lock. After a detect-path zero of `cfw_ram`, the pages root is gone; the old recovery byte is orphaned with the heap object. Whether a new lifetime should start recovery-clear or recovery-latched is **not established** and remains a separate unresolved requirement (carried from A2J-H1G).

No correction in this phase changes ordinary-operation recovery, Genesis leave, or project-transition recovery behavior.
