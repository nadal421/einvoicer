cd "C:/Users/kokic/Desktop/X/qwen-jobs"
F="C:/Users/kokic/AppData/Local/Temp/claude/20885f08053670f1/e4f728b6-0111-43ad-a718-18e7119d6445/tasks/bh1jfhd1s.output"
until grep -q ALLDONE "$F"; do sleep 10; done
cat product-facts.md job-g-vergleich-en.md > p-g-vergleich-en.md
echo "== start g-vergleich-en $(date +%T)"; python -I ../qwen.py p-g-vergleich-en.md out-g-vergleich-en.md 2>&1 | tail -2; echo "ENDONE $(date +%T)"
