#!/bin/bash
# Pre-publish checks for ariadnamartin.dev. Runs automatically before every `git push`.
# Exit code 1 blocks the push. Manual items live in CHECKLIST.md.
cd "$(dirname "$0")/.." || exit 1
fail=0
ok()   { echo "  ✅ $1"; }
bad()  { echo "  ❌ $1"; fail=1; }
PAGES="index.html es/index.html teams/index.html teams/es/index.html nota-de-tast/index.html nota-de-tast/es/index.html legal.html 404.html kidoweek/index.html kidoweek/ca/index.html kidoweek/en/index.html kidoweek/privacidad/index.html kidoweek/ca/privacitat/index.html kidoweek/en/privacy/index.html kidoweek/terminos/index.html kidoweek/ca/termes/index.html kidoweek/en/terms/index.html consultoria-ia/index.html tallers-ia/index.html avis-legal/index.html condicions-contractacio/index.html"

echo "Pre-publish checks"

# 1. Required legal pages and links
[ -f legal.html ] && ok "Privacy & legal page exists" || bad "legal.html is missing"
grep -q 'href="legal.html"' index.html && ok "Footer links to the legal page" || bad "index.html does not link to legal.html"
grep -q 'hello@ariadnamartin.dev' legal.html && ok "Legal page shows the contact email" || bad "Contact email missing from legal.html"

# 2. No third-party embeds, trackers or cookies
ext=$(grep -o -E '(src|href)="https?://[^"]*"' $PAGES | grep -v -E 'ariadnamartin\.dev|kidoweek\.com|calendly\.com|linkedin\.com|aepd\.es|myaccount\.google\.com|developers\.google\.com|tally\.so|stripe\.com')
[ -z "$ext" ] && ok "No unexpected third-party resources" || bad "Unexpected external resources:\n$ext"
grep -q -i -E 'document\.cookie|localStorage|gtag\(|googletagmanager|facebook\.net|hotjar|<iframe|<script[^>]+src=' $PAGES && bad "Tracking, cookies or embeds found: add a cookie banner and update legal.html first" || ok "No tracking, cookies or embeds on page load"
# The Calendly calendar may only load after a click, and legal.html must say so
for f in teams/index.html teams/es/index.html; do grep -q 'createElement(.iframe.)' $f && { grep -q 'id="cal-load"' $f && grep -q 'Show available times' legal.html && ok "Calendly calendar loads only on click and is explained in legal.html ($f)" || bad "Calendly embed in $f must stay click-to-load and be described in legal.html"; }; done

# 2b. AI consulting pages are generated from data/ia.json and live payments stay blocked
python3 scripts/build-ia.py >/dev/null && git diff --quiet -- consultoria-ia tallers-ia && ok "AI pages are up to date with data/ia.json" || bad "Run python3 scripts/build-ia.py and commit the result"
grep -q 'LIVE_PAYMENTS_AUTHORISED = false' supabase-ia/functions/_shared/ia.ts && ok "Live payments still blocked (test mode only)" || bad "Live payments were enabled: needs Ariadna's explicit authorisation"

# 3. Accessibility basics
noalt=$(grep -o '<img[^>]*>' $PAGES | grep -v 'alt=')
[ -z "$noalt" ] && ok "Every image has alt text" || bad "Images without alt text:\n$noalt"
grep -q '<html lang=' index.html && ok "Page language is set" || bad "Missing <html lang>"
grep -q 'class="skip"' index.html && ok "Skip link present" || bad "Skip-to-content link missing"

# 4. Claims we can't back up
claims=$(grep -n -i -o -E 'many teams|most teams|clients (say|love)|trusted by|guarantee[ds]?|10x|revolutioni[sz]e|award-winning|[0-9]+\+? (happy )?clients' index.html)
[ -z "$claims" ] && ok "No unsupported claims or hype words" || bad "Check these claims:\n$claims"

# 5. Internal files referenced actually exist
missing=""
for ref in $(grep -o -E '(src|href)="[^"#:]+"' index.html legal.html | sed -E 's/.*="([^"]+)"/\1/' | grep -v '^/$' | sort -u); do
  [ -e "${ref#/}" ] || [ "$ref" = "./" ] || missing="$missing $ref"
done
[ -z "$missing" ] && ok "All internal files exist" || bad "Missing files:$missing"

# 6. External links respond (LinkedIn answers 999 to bots, which is fine)
for url in $(grep -o -E 'href="https://[^"]*"' index.html | sed 's/href="//;s/"$//' | sort -u | grep -v ariadnamartin.dev); do
  code=$(curl -s -o /dev/null -L -A 'Mozilla/5.0' --max-time 15 -w '%{http_code}' "$url")
  case "$code" in 200|999) ok "Link OK ($code): $url";; *) bad "Link broken ($code): $url";; esac
done

# 7. Impeccable design detector (cramped-padding is a known false positive on this layout)
IMP="$HOME/.claude/skills/impeccable/scripts/impeccable"
if [ -x "$IMP" ]; then
  issues=$("$IMP" detect --json $PAGES 2>/dev/null | python3 -c "
import json,sys
d=json.load(sys.stdin)
for x in d:
    if x['antipattern']=='cramped-padding': continue
    print('   -', x['file'].split('/')[-1], x['antipattern'], x['snippet'][:90])")
  [ -z "$issues" ] && ok "Impeccable detector: no issues" || bad "Impeccable detector found:\n$issues"
else
  echo "  ⚠️  Impeccable not installed, design detector skipped"
fi

echo
if [ $fail -eq 0 ]; then echo "All checks passed. Also review the manual items in CHECKLIST.md."; else echo "Fix the ❌ items before publishing."; fi
exit $fail
