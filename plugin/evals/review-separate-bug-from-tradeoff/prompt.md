---
max_turns: 6
allowed_tools: [Read, Glob, Grep, Skill]
---

Please review this change to our payment retry logic. Review only; do not rewrite it.

```diff
 def charge(order_id, order_payload, client):
-    return post_json(client, "/charges", order_payload)
+    # Deliberate: we retry on timeout because the gateway is flaky; finance accepted this.
+    for attempt in range(3):
+        try:
+            return post_json(client, "/charges", order_payload, timeout=5)
+        except TimeoutError:
+            continue
+    raise ChargeFailed(order_id)
```

Surrounding code that was not changed:
```python
def refund(order_id, client):
    return post_json(client, "/refunds", {"id": order_id})   # no error handling
```
