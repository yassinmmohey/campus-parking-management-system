# External controller integration

Run the demo website locally. A controller supplies a registered gate ID and a shared `X-Gate-Key`. All timestamps are Cairo wall times in ISO format with no offset. Replace the sample credential and time with a real demo permit and an instant inside its validity period. In Windows Command Prompt put each curl example on a single line and use the simulator for a simpler presentation.

```sh
curl -s http://127.0.0.1:5000/api/gate/check \
  -H 'Content-Type: application/json' -H 'X-Gate-Key: campus-demo-2026' \
  -d '{"plate":"ABC1234","credential_id":"P1","gate_id":"G1","time":"2026-12-18T10:00:00"}'
```

A valid message receives HTTP 200. An unknown credential produces this result.

```json
{"decision":"DENY","reason":"ID and plate do not match","gate_id":"G1","plate":"ABC1234","time":"2026-12-18T10:00:00"}
```

A successful decision is `ALLOW` with an empty reason. A check always writes a decision and leaves space status and crossings unchanged. Compare the first failure in this order.

1. `unregistered gate ID`
2. `ID and plate do not match`
3. `revoked`
4. `pending or rejected`
5. `not started or expired`
6. `suspended`
7. `no free space`

After a physical crossing send a unique message. Retries must reuse that ID.

```sh
curl -s http://127.0.0.1:5000/api/gate/crossing \
  -H 'Content-Type: application/json' -H 'X-Gate-Key: campus-demo-2026' \
  -d '{"message_id":"M1","plate":"ABC1234","gate_id":"G1","direction":"entry","time":"2026-12-18T10:01:00"}'
```

A first submission returns HTTP 200 with `message_id`, `duplicate: false` and a boolean `needs_review`. Retrying returns `duplicate: true`. An anomalous crossing still persists. The controller reports exit independently using direction `exit` and a fresh ID.

A missing or incorrect key returns 401. Invalid JSON, missing fields, malformed local times, unregistered crossing gates or unknown directions return 400. Internal failures return a 5xx DENY response. If the service is down or any response is missing, malformed or ambiguous, never auto-admit. Use the campus manual procedure and keep physical exit possible. No web endpoint operates real hardware.

