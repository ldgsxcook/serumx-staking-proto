"""Set the public address and IDL options in a disposable build checkout."""
import re
import sys
from pathlib import Path


if len(sys.argv) != 2 or not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}", sys.argv[1]):
    raise SystemExit("Usage: set-build-program-id.py SOLANA_PUBLIC_PROGRAM_ADDRESS")

program_id = sys.argv[1]
root = Path(__file__).resolve().parents[1]
program = root / "programs/workspace/src/lib.rs"
anchor = root / "Anchor.toml"

source, count = re.subn(
    r'^declare_id!\("[1-9A-HJ-NP-Za-km-z]+"\);$',
    f'declare_id!("{program_id}");',
    program.read_text(),
    flags=re.MULTILINE,
)
if count != 1:
    raise SystemExit("Expected exactly one declare_id! in the staking program")

config, count = re.subn(
    r'(\[programs\.devnet\]\s*\nworkspace\s*=\s*")[1-9A-HJ-NP-Za-km-z]+(")',
    lambda match: f"{match[1]}{program_id}{match[2]}",
    anchor.read_text(),
)
if count != 1:
    raise SystemExit("Expected exactly one Workspace program address for devnet")

# Anchor 0.31 cannot generate reliable resolution hints for these seed
# expressions on the pinned host compiler. Runtime checks are unchanged.
config, count = re.subn(r"^resolution\s*=\s*true$", "resolution = false", config, flags=re.MULTILINE)
if count != 1:
    raise SystemExit("Expected resolution = true in Anchor.toml")

program.write_text(source)
anchor.write_text(config)
