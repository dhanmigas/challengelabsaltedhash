# test_salts_and_pwlist_inline.py
import hashlib
import time

TARGET = "06f6fe0f73c6e197ee43eff4e5f7d10fb9e438b2".lower()

# -----------------------
# Candidate salts (edit as needed)
# -----------------------
CANDIDATE_SALTS = [
    "Sparky",
    "sparky",
    "Cross-Out",
    "CrossOut",
    "cross-out",
    "crossout",
    "exploringsecurity",
    "ExploringSecurity",
    "www.exploringsecurity.com",
    "sitekey",
    "site_key",
    "secret",
    "password",
    "salt",
    "site",
    "admin",
    "Sparky2010",
    "explore",
    "security"
]

# We'll automatically generate common variants for each candidate:
# lower, upper, capitalized, appended "2010"/"123", prefixed "123", with - and _
def generate_variants(base_list):
    out = set()
    suffixes = ["", "2010", "123", "01"]
    prefixes = ["", "123", "01"]
    connectors = ["", "-", "_"]
    for b in base_list:
        b_stripped = b.strip()
        if not b_stripped:
            continue
        forms = {b_stripped, b_stripped.lower(), b_stripped.upper(), b_stripped.capitalize()}
        for form in forms:
            for suf in suffixes:
                for pre in prefixes:
                    for conn in connectors:
                        cand = f"{pre}{form}{conn}{suf}" if conn and (pre or suf) else f"{pre}{form}{suf}"
                        out.add(cand)
    return sorted(out)

SALTS = generate_variants(CANDIDATE_SALTS)

# -----------------------
# Password candidate generation (digits 5-7 by default)
# -----------------------
MAX_PWS = 200000   # keep batch manageable; increase if you want to try more
KNOWN_PWS = []
for L in (5, 6, 7):
    start = 10**(L-1)
    end = 10**L
    for i in range(start, end):
        KNOWN_PWS.append(str(i))
        if len(KNOWN_PWS) >= MAX_PWS:
            break
    if len(KNOWN_PWS) >= MAX_PWS:
        break

print(f"[+] Using {len(SALTS)} salt candidates (including variants).")
print(f"[+] Using {len(KNOWN_PWS)} password candidates (digits 5-7, limited by MAX_PWS={MAX_PWS}).")
print("[+] Starting search... (will print a progress update every 100k tries)")

# -----------------------
# Search loop
# -----------------------
start_time = time.time()
tries = 0
progress_interval = 100000

for salt in SALTS:
    for pw in KNOWN_PWS:
        tries += 1
        # try salt + pass
        if hashlib.sha1((salt + pw).encode()).hexdigest() == TARGET:
            print(f"\nFOUND: salt='{salt}' password='{pw}' order='salt+pass'")
            print(f"Tried {tries} candidates in {time.time() - start_time:.1f}s")
            raise SystemExit(0)
        # try pass + salt
        if hashlib.sha1((pw + salt).encode()).hexdigest() == TARGET:
            print(f"\nFOUND: salt='{salt}' password='{pw}' order='pass+salt'")
            print(f"Tried {tries} candidates in {time.time() - start_time:.1f}s")
            raise SystemExit(0)
        if tries % progress_interval == 0:
            elapsed = time.time() - start_time
            print(f"[+] Tried {tries:,} combinations — elapsed {elapsed:.1f}s — last salt='{salt}' last_pw='{pw}'")

print("[-] Exhausted provided salts and pw batch — no match found.")
print(f"[-] Total tries: {tries:,} — elapsed {time.time() - start_time:.1f}s")

