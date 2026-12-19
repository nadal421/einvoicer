from pathlib import Path

src = Path(r"C:\Users\Administrator\Desktop\Work\X\social-autopilot\render_posts.py")
t = src.read_text(encoding="utf-8")
old = 'BUILD = os.path.join(ROOT, "build", "posts.json")'
new = 'BUILD = os.path.join(ROOT, "build", "posts-next.json")'
assert old in t, "BUILD line not found"
t = t.replace(old, new)
out = Path(r"C:\Users\Administrator\Desktop\Work\X\social-autopilot\render_posts_next.py")
out.write_text(t, encoding="utf-8")
print("written", out, "posts-next" in t)
