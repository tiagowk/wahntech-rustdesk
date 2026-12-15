#!/usr/bin/env python3
"""Patch libs/hbb_common/src/config.rs with custom RENDEZVOUS_SERVER and RS_PUB_KEY."""

import os
import pathlib
import re
import sys

CONFIG_PATH = pathlib.Path("libs/hbb_common/src/config.rs")

server = os.environ.get("RENDEZVOUS_SERVER", "").strip()
pub_key = os.environ.get("RS_PUB_KEY", "").strip()

if not server:
    print("::error::RENDEZVOUS_SERVER secret is empty or not set!", file=sys.stderr)
    sys.exit(1)

if not pub_key:
    print("::error::RS_PUB_KEY secret is empty or not set!", file=sys.stderr)
    sys.exit(1)

if not CONFIG_PATH.is_file():
    print(f"::error::{CONFIG_PATH} not found (was submodules: recursive checked out?)", file=sys.stderr)
    sys.exit(1)

text = CONFIG_PATH.read_text(encoding="utf-8")

esc_server = server.replace("\\", "\\\\").replace('"', '\\"')
esc_key = pub_key.replace("\\", "\\\\").replace('"', '\\"')

srv_replacement = f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{esc_server}"];'
key_replacement = f'pub const RS_PUB_KEY: &str = "{esc_key}";'

new_text, n_srv = re.subn(
    r'pub const RENDEZVOUS_SERVERS:\s*&\[&str\]\s*=\s*&\[[^\]]*\];',
    lambda _m: srv_replacement,
    text,
    count=1,
)
if n_srv != 1:
    print("::error::Failed to match RENDEZVOUS_SERVERS in config.rs", file=sys.stderr)
    sys.exit(1)

new_text, n_key = re.subn(
    r'pub const RS_PUB_KEY:\s*&str\s*=\s*"[^"]*";',
    lambda _m: key_replacement,
    new_text,
    count=1,
)
if n_key != 1:
    print("::error::Failed to match RS_PUB_KEY in config.rs", file=sys.stderr)
    sys.exit(1)

CONFIG_PATH.write_text(new_text, encoding="utf-8")
print(f"Patched {CONFIG_PATH}: RENDEZVOUS_SERVERS={server}, RS_PUB_KEY=(len {len(pub_key)})")
