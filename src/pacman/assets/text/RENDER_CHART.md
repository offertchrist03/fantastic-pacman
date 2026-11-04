# Render Package Facade Documentation

The `render` package facade acts as the primary public interface and navigation controller for the Pac-Man game user interface. It manages state transitions between screens (Main Menu, Game, Instructions, Readme, and Game Over/Win screens) and handles user inputs (keyboard shortcuts and button clicks).

---

## Navigation & Screen State Flow Chart

```
                   ┌────────────────────────┐
                   │       MAIN MENU        │
                   └─┬───┬───┬───────────┬──┘
                     │   │   │           │
     ┌───────────────┘   │   └──────┐    └───────────────┐
  [ENTER]               [H]        [R]                [ESC]
     │                   │          │                    │
     ▼                   ▼          ▼                    ▼
┌──────────┐       ┌──────────┐ ┌──────────┐       ┌──────────┐
│   GAME   │       │HELP / INS│ │  README  │       │ QUIT GAME│
└────┬─────┘       └────┬─────┘ └────┬─────┘       └──────────┘
     │                  │            │
  [Win/Loss]         [ESC]        [ESC]
     │                  │            │
     ▼                  └──────┬─────┘
┌──────────┐                   │
│ WIN/LOSE │                   │
└────┬─────┘                   │
     │                         │
  [ENTER / ESC]                │
     │                         │
     └─────────────────────────┴──────────────────────► (Return to Main Menu)
```

---

## Screen Actions & Control Mapping

### 1. Main Menu Screen
Upon initial launch, the application displays the **Main Menu**.

| Input / Action | Result / Redirection | Notes |
| :--- | :--- | :--- |
| **`ENTER`** | Redirects to **GAME** page | Starts a new playthrough. |
| **`H`** or **Help Button** | Redirects to **INSTRUCTION** page | Displays game controls and rules. |
| **`R`** or **Readme Button** | Redirects to **README** page | Displays project documentation/credits. |
| **`ESC`** | **Quit Game** | Exits the application. |

---

### 2. Instruction & Readme Pages

| Input / Action | Result / Redirection | Notes |
| :--- | :--- | :--- |
| **`ESC`** | Redirects to **MAIN MENU** | Returns user to menu state. |

---

### 3. Game Page

| Input / Action | Result / Redirection | Notes |
| :--- | :--- | :--- |
| **`WASD`** or **Arrow Keys** | Move Pac-Man | Controls Pac-Man's movement direction. |
| **`SPACE`** or **`P`** | Pause Game | Toggles the game pause state. |
| **`C`** | Toggle Cheat Mode | Makes **Pac-Man invulnerable** (non-edible) and makes **ghosts edible**. |
| **`ESC`** | Redirects to **MAIN MENU** | Exits active game session back to main menu. |

---

### 4. Win / Lose Page (Game End)

| Input / Action | Result / Redirection | Notes |
| :--- | :--- | :--- |
| **`ENTER`** | **Save & Redirect** | Saves current player score and pseudonym to `highscore_file` (configured in `RenderConfig`), then redirects to **MAIN MENU**. |
| **`ESC`** | **Discard & Redirect** | Redirects to **MAIN MENU** without saving score or player pseudonym. |

---

## Configuration Integration (`RenderConfig`)

The facade interacts with `RenderConfig` to manage persistency and system settings:
* **`highscore_file`**: Defines the target file path where high scores and player pseudonyms are stored when confirmed with `ENTER` on the Win/Lose screen.
