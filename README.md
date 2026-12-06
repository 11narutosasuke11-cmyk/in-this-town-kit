# In This Town Kit

A free starter kit for making blocky "In this town…" story Shorts in Blender.

![Demo scene](preview.png)

## What's inside

| File | What it does |
|---|---|
| `blocky_character.py` | Blender script: builds blocky characters with faces, a walk cycle where the planted foot stays put, an idle breathing loop, and a vertical 9:16 demo town scene |
| `STORY_TEMPLATE.md` | Fill-in-the-blanks template for a 30–60 second "In this town" story |
| `HOOK_GUIDE.md` | How to write the first 1–2 seconds so people don't swipe away |
| `SHOT_LIST.md` | A simple shot list to plan camera angles before you animate |

## Quick start

1. Install [Blender](https://www.blender.org/download/) (4.2 or newer, free).
2. Open the **Scripting** tab, open `blocky_character.py` and press **Run Script**.
3. Press **Space** to play: one character walks into town and stops, the other stands and breathes.

To make your own characters, add lines like these at the bottom of the script,
after `build_demo_scene()`:

```python
kid = make_character("Kid", location=(0, 4, 0),
                     skin=(1.0, 0.8, 0.25), shirt=(0.2, 0.8, 0.3))
end = add_walk(kid, start=1, cycles=3)
add_idle(kid, end, end + 60)
```

## Roadmap

- [ ] More face expressions (happy, angry, shocked, crying)
- [ ] Jump and sit animations
- [ ] Camera presets (close-up, over-the-shoulder, dramatic zoom)
- [ ] One-click render to MP4

## Contributing

Ideas, bug reports and pull requests are welcome. Open an issue if something
looks wrong, like feet sliding or limbs clipping, or if you want a new animation.

## License

MIT. Free to use in your own videos, including monetized ones.
