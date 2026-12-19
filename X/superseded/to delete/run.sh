cd "C:/Users/kokic/Desktop/X/qwen-jobs"
for j in so-funktionierts about faq; do cat product-facts.md "job-$j.md" > "p-$j.md"; python -I ../qwen.py "p-$j.md" "out-$j.md" --facts; done
