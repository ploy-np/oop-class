# Runs the same six lines of client code against the three Inventory versions.
# Lines 1-3 use the public interface; lines 4-6 reach into the private _items.
import importlib
import json
import sys

CLIENTS = [
    'inv.add("pear", 2)',
    'inv.quantity("kiwi")',
    'inv.names()',
    'inv._items.append(("pear", 2))',
    '[n for n, q in inv._items]',
    'inv._items[0][1]',
]
VERSIONS = ["inventory_v1", "inventory_v2", "inventory_v3"]

results = {}
for v in VERSIONS:
    mod = importlib.import_module(v)
    results[v] = []
    for line in CLIENTS:
        inv = mod.Inventory()
        inv.add("apple", 3)
        inv.add("kiwi", 5)
        try:
            value = eval(line)
            results[v].append({"ok": True, "text": repr(value)})
        except Exception as e:
            results[v].append({"ok": False, "text": f"{type(e).__name__}: {e}"})

if "--json" in sys.argv:
    print(json.dumps({"clients": CLIENTS, "results": results}))
else:
    for i, line in enumerate(CLIENTS):
        print(line)
        for v in VERSIONS:
            r = results[v][i]
            print(f"   {v}: {'ok ' if r['ok'] else 'ERR'} {r['text']}")
