# Fractured‑Heart: A 2D Zelda‑Inspired Adventure Game

**2nd place — Alnoor Game Dev Competition**

**Project Title:** Fractured‑Heart
**Team:** Wildan, Mahtab, Marwan, Abizar, Yousif Faisal
**Date:** February 2025

Claude was used to recover and fill the broken files and assets 12/15/2026. The rest of this project was student-made

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Running the Game](#2-running-the-game)
3. [Controls](#3-controls)
4. [Design Strategies](#4-design-strategies)
5. [Development Process](#5-development-process)
6. [Team Contributions](#6-team-contributions)
7. [Code Overview](#7-code-overview)
8. [Project Status](#8-project-status)

---

## 1. Introduction

**Fractured‑Heart** is a 2D top‑down adventure game inspired by classic Zelda titles, built in Python with Pygame. Players fight waves of respawning enemies in **Endless Mode**, using melee weapons and magic, earning XP, and spending it on upgrades that get more expensive each time.

### Objectives
- **Engaging gameplay:** dynamic combat, magic, and character progression.
- **Smooth performance:** area‑based, time‑based enemy respawning that avoids needless work.
- **Collaborative development:** split the work by team members' strengths and manage it with GitHub.

---

## 2. Running the Game

The game loads its files from `../assets`, `../audio`, `../graphics` and `../map`, so **run it from inside the `code` folder**.

```bash
pip install pygame-ce
cd code
python main.py
```

`pygame-ce` is a drop‑in replacement for `pygame` that ships wheels for newer Python versions. Regular `pygame` also works on Python 3.13 or older.

**Requirements:** Python 3.10+, a 1280 × 720 display, about 500 MB of free disk space.

---

## 3. Controls

| Key | Action |
| --- | --- |
| W, A, S, D | Move |
| Space | Attack |
