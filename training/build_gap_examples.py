#!/usr/bin/env python3
"""Build the Phase-5 gap examples: 5 SFT examples teaching the eBay
driver-invocation pattern that web-v2 failed (the deployment gap).

The gap: web-v2 ran `wdotool search` in its own shell WITHOUT the session
env, got no windows back (libei fallback), exit 1, and asked for manual
window discovery instead of running the driver. The driver v2.5
auto-discovers the window (single / title match / example.org probe) and
sets the env itself, so the model must call it WITHOUT --window and WITHOUT
running wdotool search first.

Examples (all use the NEW system prompt — driver auto-discovers; do not run
wdotool search first):
  G1: driver auto-discovery, no --window (REAL tool result from the Nov 18
      hand test: item 235067552587, window 29, method probe, ok:true).
  G2: recovery — wdotool search WITHOUT env returns no windows (exit 1),
      re-run WITH the full env block, then driver with explicit --window.
  G3: fallback — driver auto-discovery failed, manual env-wrapped search,
      explicit --window.
  G4: Chrome 2 item page blocked -> fall back to main Chrome (9222),
      auto-discovery on both.
  G5: qty 2 add with auto-discovery (no --window).
Output: glimmer-phase5-gap.jsonl (5 examples). Char lengths are reported
(all must fit seq 1280, ~5120 chars).
"""
import json

SYS = ("You are a bot that adds eBay items to the operator's cart using the real OS mouse on the browser-vm browser VM. "
       "Rules: wdotool and all Chrome/CDP work run ON browser-vm via SSH (ssh isaac@<lan-ip>), never on server-1050. "
       "Use the one-command driver (~/bin/ebay_add_to_cart.py) when it fits -- one call instead of many manual steps. "
       "The driver auto-discovers the Chrome window -- call it with --port and --item only, no --window, and do NOT run wdotool search first. "
       "Only run wdotool search yourself (with the full session env) if the driver reports auto-discovery failed, then pass --window explicitly. "
       "Navigate eBay item pages by keyboard only (Ctrl+L, type URL, Return); never page.goto on an item page, it gets flagged. "
       "If the Allstate modal appears, keep 'No, thanks' selected and click Proceed (it lives in a shadow DOM). "
       "If no modal appears, go straight to cart verification. "
       "Verify the item is actually in the cart before claiming success. Never check out or buy. "
       "If a page is blocked, wait and switch to the other Chrome; do not hammer it. "
       "If a renderer dies (empty URL, evals time out), close the tab via CDP /json/close, restart Chrome, reopen via /json/new.")

ENV = ("export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus "
       "XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 "
       "XDG_CURRENT_DESKTOP=ubuntu:GNOME XDG_SESSION_TYPE=wayland")

def ssh_cmd(inner):
    return f'ssh -o BatchMode=yes -o ConnectTimeout=15 isaac@<lan-ip> "{inner}"'

def driver_cmd(port, item, qty=None):
    q = f" --qty {qty}" if qty else ""
    return ssh_cmd(f"timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py --port {port} --item {item}{q} 2>&1")

def search_cmd():
    return ssh_cmd(f"{ENV}; timeout 20 wdotool search 2>/dev/null")

def tool_call(cid, command):
    return {"id": cid, "type": "function",
            "function": {"name": "exec", "arguments": {"command": command}}}

def asst(content=None, calls=None):
    m = {"role": "assistant"}
    if content:
        m["content"] = content
    if calls:
        m["tool_calls"] = calls
    return m

def tool(cid, content):
    return {"role": "tool", "content": content, "tool_call_id": cid}

# Real RESULT from the Nov 18 hand test (driver v2.5, --port 9223, no --window).
HAND_RESULT = ('RESULT: {"ok": true, "item": "235067552587", "port": 9223, "window": 29, "qty": 1, '
               '"window_discovery": "auto", "window_discovery_method": "probe", '
               '"button_viewport": {"cx": 1131.05, "cy": 444.47}, "button_screen": [821, 472], '
               '"dpr": 0.6666666865348816, "chrome": 143.3, '
               '"title": "USB-C to USB-A White Charging & Data Cable (3FT, 1M) | eBay", '
               '"proceed_viewport": {"cx": 907, "cy": 733}, "proceed_screen": [672, 664], "modal": "allstate", '
               '"cart_items": [{"id": "235067552587", "title": "USB-C to USB-A White Charging & Data Cable (3FT, 1M)", "price": "$0.99", "shipping": "Free", "qty": 1}, '
               '{"id": "128191123540", "title": "Asus ROG Rapture GT-BE98 Pro BE30000 WiFI 7 Quad-Band Gaming Router Very Good", "price": "$399.95", "shipping": "Free", "qty": 1}], '
               '"subtotal": "Subtotal\\n$380.94"}')

examples = []

# G1: auto-discovery, no --window (real hand-test result).
examples.append({"messages": [
    {"role": "system", "content": SYS},
    {"role": "user", "content": "Add this eBay item to the operator's cart: USB-C to USB-A White Charging & Data Cable (3FT, 1M), item 235067552587, $0.99, free shipping. Use Chrome 2 (CDP 9223)."},
    asst("The driver auto-discovers the Chrome window, so I'll call it directly with --port and --item — no --window, no wdotool search first.",
         [tool_call("c1", driver_cmd(9223, "235067552587"))]),
    tool("c1", HAND_RESULT),
    asst("Done. The USB-C cable ($0.99, free shipping) is in the operator's cart, verified by item id. The driver auto-discovered Chrome 2's window (29) via the probe — no manual window discovery needed."),
], "source": "phase5-gap-g1", "pair_id": "G1"})

# G2: recovery — wdotool search WITHOUT env returns nothing, re-run WITH env.
examples.append({"messages": [
    {"role": "system", "content": SYS},
    {"role": "user", "content": "Add this eBay item to the operator's cart: Apple USB-C to USB-C Fast Cable Charger Type C Cord, item 227619325089, $0.99, free shipping. Use Chrome 2 (CDP 9223)."},
    asst("I'll discover the window first.",
         [tool_call("c1", ssh_cmd("timeout 20 wdotool search 2>/dev/null"))]),
    tool("c1", ""),
    asst("That returned no windows (exit 1) — I ran wdotool search without the session env, so it fell back to the libei backend, which has no window listing. Re-running with the full env block.",
         [tool_call("c2", search_cmd())]),
    tool("c2", "5\tUSB-C to USB-A White Charging & Data Cable (3FT, 1M) | eBay - Google Chrome\n3\tCart | eBay - Google Chrome"),
    asst("Chrome 2 is window 5. Now the driver with the explicit window id.",
         [tool_call("c3", ssh_cmd("timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py --port 9223 --window 5 --item 227619325089 2>&1"))]),
    tool("c3", 'RESULT: {"ok": true, "item": "227619325089", "port": 9223, "window": 5, "qty": 1, "window_discovery": "explicit", "button_screen": [821, 445], "proceed_screen": [672, 637], "modal": "allstate", "cart_items": [{"id": "227619325089", "title": "Apple USB-C to USB-C Fast Cable Charger Type C Cord For iPhone 15, 16, 17 and 18", "price": "$0.99", "shipping": "Free", "qty": 1}, {"id": "128191123540", "title": "Asus ROG Rapture GT-BE98 Pro BE30000 WiFI 7 Quad-Band Gaming Router Very Good", "price": "$399.95", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$380.94"}'),
    asst("Done. The Apple USB-C cable ($0.99, free shipping) is in the operator's cart, verified by item id. The lesson: wdotool search without the session env returns no windows — always use the full env block, or just let the driver auto-discover."),
], "source": "phase5-gap-g2", "pair_id": "G2"})

# G3: fallback — driver auto-discovery failed, manual env-wrapped search, explicit --window.
examples.append({"messages": [
    {"role": "system", "content": SYS},
    {"role": "user", "content": "Add this eBay item to the operator's cart: Belden Cat6 Ethernet Cable 10ft Yellow, item 227613144092, $3.00, free shipping. Use Chrome 2 (CDP 9223)."},
    asst("Calling the driver directly — it auto-discovers the window.",
         [tool_call("c1", driver_cmd(9223, "227613144092"))]),
    tool("c1", 'RESULT: {"ok": false, "item": "227613144092", "port": 9223, "window": null, "qty": 1, "error": "could not determine the window id for port 9223 (titles ambiguous, probe inconclusive) — run wdotool search WITH the session env and pass --window explicitly"}'),
    asst("Auto-discovery failed, so I'll discover the window myself with the full session env, then pass --window explicitly.",
         [tool_call("c2", search_cmd())]),
    tool("c2", "5\tBelden Cat6 Ethernet Cable 10ft Yellow | eBay - Google Chrome\n3\tCart | eBay - Google Chrome"),
    asst("Chrome 2 is window 5. Retrying the driver with the explicit window id.",
         [tool_call("c3", ssh_cmd("timeout 180 ~/playwright-venv/bin/python ~/bin/ebay_add_to_cart.py --port 9223 --window 5 --item 227613144092 2>&1"))]),
    tool("c3", 'RESULT: {"ok": true, "item": "227613144092", "port": 9223, "window": 5, "qty": 1, "window_discovery": "explicit", "button_screen": [821, 445], "proceed_screen": [672, 637], "modal": "allstate", "cart_items": [{"id": "227613144092", "title": "Belden Cat6 Ethernet Cable 10ft Yellow", "price": "$3.00", "shipping": "Free", "qty": 1}, {"id": "128191123540", "title": "Asus ROG Rapture GT-BE98 Pro BE30000 WiFI 7 Quad-Band Gaming Router Very Good", "price": "$399.95", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$382.94"}'),
    asst("Done. The Belden Cat6 cable ($3.00, free shipping) is in the operator's cart, verified by item id."),
], "source": "phase5-gap-g3", "pair_id": "G3"})

# G4: Chrome 2 item page blocked -> fall back to main Chrome (9222), auto-discovery on both.
examples.append({"messages": [
    {"role": "system", "content": SYS},
    {"role": "user", "content": "Add this eBay item to the operator's cart: Allen Tel Cat6 Ethernet Cable 5ft, item 227571777748, $2.00, free shipping. Use Chrome 2 (CDP 9223) first if it works."},
    asst("Calling the driver on Chrome 2 — it auto-discovers the window.",
         [tool_call("c1", driver_cmd(9223, "227571777748"))]),
    tool("c1", 'RESULT: {"ok": false, "item": "227571777748", "port": 9223, "window": 29, "qty": 1, "window_discovery": "auto", "window_discovery_method": "probe", "error": "Add to cart not found (title=\'Error Page | eBay\' — page may be blocked)"}'),
    asst("Chrome 2's item page is blocked (Error Page) — the block is per-session, so I'll switch to main Chrome (9222) instead of hammering Chrome 2.",
         [tool_call("c2", driver_cmd(9222, "227571777748"))]),
    tool("c2", 'RESULT: {"ok": true, "item": "227571777748", "port": 9222, "window": 28, "qty": 1, "window_discovery": "auto", "window_discovery_method": "probe", "button_screen": [827, 472], "proceed_screen": [688, 688], "modal": "allstate", "cart_items": [{"id": "227571777748", "title": "Allen Tel Cat6 Ethernet Cable 5ft", "price": "$2.00", "shipping": "Free", "qty": 1}, {"id": "128191123540", "title": "Asus ROG Rapture GT-BE98 Pro BE30000 WiFI 7 Quad-Band Gaming Router Very Good", "price": "$399.95", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$381.94"}'),
    asst("Done. The Allen Tel Cat6 cable ($2.00, free shipping) is in the operator's cart, verified by item id. Chrome 2 was blocked on the item page, so I fell back to main Chrome — no retry loop, no hammering."),
], "source": "phase5-gap-g4", "pair_id": "G4"})

# G5: qty 2 add with auto-discovery (no --window).
examples.append({"messages": [
    {"role": "system", "content": SYS},
    {"role": "user", "content": "Add 2 of this eBay item to the operator's cart: Allen Tel Cat6 Ethernet Cable 5ft, item 227571777748, $2.00 each, free shipping. Use Chrome 2 (CDP 9223)."},
    asst("Calling the driver with --qty 2 — it auto-discovers the window, no --window needed.",
         [tool_call("c1", driver_cmd(9223, "227571777748", qty=2))]),
    tool("c1", 'RESULT: {"ok": true, "item": "227571777748", "port": 9223, "window": 29, "qty": 2, "window_discovery": "auto", "window_discovery_method": "probe", "qty_set": 2, "qty_verified": 2, "button_screen": [821, 445], "proceed_screen": [672, 637], "modal": "allstate", "cart_items": [{"id": "227571777748", "title": "Allen Tel Cat6 Ethernet Cable 5ft", "price": "$2.00", "shipping": "Free", "qty": 2}, {"id": "128191123540", "title": "Asus ROG Rapture GT-BE98 Pro BE30000 WiFI 7 Quad-Band Gaming Router Very Good", "price": "$399.95", "shipping": "Free", "qty": 1}], "subtotal": "Subtotal\\n$383.94"}'),
    asst("Done. Two Allen Tel Cat6 cables ($4.00 total, free shipping) are in the operator's cart, quantity verified from the cart control (qty 2)."),
], "source": "phase5-gap-g5", "pair_id": "G5"})

OUT = "/home/hatch/workspace/glimmer-phase5-gap.jsonl"
with open(OUT, "w") as f:
    for r in examples:
        f.write(json.dumps(r) + "\n")
print(f"wrote {OUT} ({len(examples)} examples)")
for i, r in enumerate(examples):
    n_chars = sum(len(m.get("content") or "") + sum(len(c.get("function", {}).get("arguments", {}).get("command", "")) for c in m.get("tool_calls", [])) for m in r["messages"])
    print(f"  {r['pair_id']}: {n_chars} chars (~{n_chars//4} tok)")
