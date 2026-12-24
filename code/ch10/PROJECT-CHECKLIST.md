# Project checklist (2147330, week 13)

Copy this file into your repository and tick the boxes as a group. Tick it before your Individual Coding Audit (week 13) and the presentation (week 15).

## 1. The game runs
- [ ] `git clone` + `pip install -r requirements.txt` + `python main.py` works on a classmate's computer.
- [ ] The loop is events → update → draw → tick, and movement uses `dt` (Ch7).
- [ ] Nothing in the loop blocks: no `input()`, no `time.sleep()`, no network call (Ch7, Ch10).

## 2. Object-oriented design
- [ ] Each kind of thing on screen is a class with `update` and `draw`, or a `pygame.sprite.Sprite` in a `Group` (Ch7).
- [ ] Inheritance only where "is-a" holds; composition elsewhere (Ch4, Ch5).
- [ ] No `isinstance` or `if kind == …` chains where polymorphism would do (Ch5).
- [ ] State is protected: attributes are changed through methods or validated properties (Ch4, Ch5).
- [ ] At least one pattern, used where it fits: State for scenes, Observer for events, Strategy for behaviour (Ch6, Ch7).
- [ ] The rules (score, levels, win/lose) live in classes that don't draw, so you can test them (Ch7).

## 3. Diagrams
- [ ] `docs/class-diagram.png` (or `.svg`) is up to date with the code (Ch6).
- [ ] It shows the right arrows: inheritance, composition, aggregation, association, dependency, with multiplicities.
- [ ] `docs/sequence-diagram.png` (or `.svg`): one scenario of the feature, e.g. the game loop asks for data, a worker calls the API, the loop keeps drawing, the result comes back. The lifelines are your real objects (Ch7, Ch10).
- [ ] A state diagram of your scenes (menu, playing, paused, game over).

## 4. The concurrency or API feature
- [ ] One feature that fetches, computes or loads in the background: a thread with a queue, a pool, or asyncio (Ch8–Ch10).
- [ ] The game keeps drawing while it runs. You can show this in the demo.
- [ ] Failures are handled: a timeout, an error message on screen, the game still playable without the network.
- [ ] No API keys or passwords in git (`.env` + `.gitignore`) (Ch8).

## 5. Tests and tools
- [ ] `pytest` runs and passes, with tests for the rules and for at least one class of the feature (Ch3, Ch7).
- [ ] Code is PEP 8 (`ruff check .` is clean or nearly so) (Ch1).
- [ ] Every member has commits; work happens on branches with pull requests (W5).

## 6. README
- [ ] How to install and run, the controls, and a screenshot.
- [ ] Which OOP techniques and patterns you used, and where (file and class names).
- [ ] What the concurrency/API feature does and how it avoids freezing the game.

## Week 13 target
The repository is public and the game is about 70% done: it starts, plays, and ends, and the feature works in a simple form.
