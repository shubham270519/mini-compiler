# Mini Compiler Studio

A **mini programming language** and **tree-walking interpreter** built in Python for a Compiler Design PBL project. Write code in a small custom language, compile it through a classic pipeline (lexer → parser → AST → interpreter), and run it from a modern desktop GUI—with optional **voice-to-text** and **text-to-speech** for hands-free coding.

---

## Features

- **Custom language** with variables, arithmetic, comparisons, strings, `print`, `if/else`, `while`, and functions
- **Full compiler pipeline** implemented in modular Python modules
- **Desktop GUI** with dark theme (CustomTkinter)
- **Voice → Code** — dictate code using the microphone (Windows built-in speech recognition)
- **Read Code / Read Output** — text-to-speech for source and program output
- **Sample program** loader for quick demos

---

## Architecture

```
Source Code
    ↓
lexer.py          → Token stream
    ↓
my_parser.py      → Abstract Syntax Tree (AST)
    ↓
ast_nodes.py      → AST node definitions
    ↓
my_interpreter.py → Execution & runtime environment
    ↓
Output (print)
```

| Module | Role |
|--------|------|
| `lexer.py` | Lexical analysis (regex-based tokenizer) |
| `my_parser.py` | Syntax analysis (recursive-descent parser) |
| `ast_nodes.py` | AST data structures |
| `my_interpreter.py` | Semantic execution & scoping |
| `gui.py` | Graphical front-end |
| `voice_service.py` | Speech input/output helpers |
| `main.py` | CLI demo runner |

---

## Language Syntax (Overview)

| Construct | Example |
|-----------|---------|
| Variable declaration | `let x = 10;` |
| Assignment | `x = x + 1;` |
| Print | `print sum;` |
| If / else | `if (x > 0) { print x; } else { print 0; }` |
| While loop | `while (count > 0) { print count; count = count - 1; }` |
| Function | `fn greet(name) { print name; }` |
| Function call | `greet("Hello");` |

**Supported operators:** `+` `-` `*` `/` `==` `!=` `<` `>` `<=` `>=`

---

## Requirements

- Python 3.10+ (tested on Python 3.14)
- Windows recommended for voice input (uses system speech APIs)
- Microphone for voice-to-text

---

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
pip install -r requirements.txt
```

---

## Usage

### GUI (recommended)

```bash
python gui.py
```

1. Type or paste code in the editor (or click **Sample**).
2. Click **▶ Run** to execute.
3. Use **🎤 Voice → Code** to dictate (say words like *semicolon*, *equals*, *open brace* for symbols).
4. Use **🔊 Read Code** or **🔊 Read Output** for text-to-speech.

### CLI

```bash
python main.py
```

Runs a built-in sample program in the terminal.

---

## Sample Program

```text
fn greet(name) {
    print name;
}

let x = 10;
let y = 20;
let sum = x + y;
print sum;

greet("Hello");

let count = 3;
while (count > 0) {
    print count;
    count = count - 1;
}

if (sum > 25) {
    print sum;
} else {
    print 0;
}
```

**Expected output:**

```text
30
Hello
3
2
1
30
```

---

## PBL / Team Roles Mapping

| Part | Description | Files |
|------|-------------|-------|
| Part 1 | Language design (syntax & semantics) | Design reflected in `lexer.py`, `my_parser.py` |
| Part 2 | Compiler front-end (lexer + parser) | `lexer.py`, `my_parser.py` |
| Part 3 | AST & core execution | `ast_nodes.py`, `my_interpreter.py` |
| Part 4 | Language features implementation | `lexer.py`, `my_parser.py`, `ast_nodes.py`, `my_interpreter.py` |

---

## Project Structure

```text
.
├── ast_nodes.py       # AST node classes
├── lexer.py           # Tokenizer
├── my_parser.py       # Parser
├── my_interpreter.py  # Interpreter
├── gui.py             # GUI application
├── voice_service.py   # Voice I/O
├── main.py            # CLI entry point
├── requirements.txt   # Python dependencies
└── README.md
```

---

## Tech Stack

- **Language:** Python 3
- **GUI:** CustomTkinter
- **Speech:** Windows SAPI (STT), pyttsx3 (TTS)

---

## Limitations

- Interpreter-only (no machine code / bytecode generation)
- No `return` statement in functions
- Simplified operator precedence
- Block scopes do not create separate environments (function calls do)

---

## License

This project was created for academic / PBL purposes. Add your preferred license (e.g. MIT) if you publish publicly.

---

## Authors

Add your team member names and roll numbers here.
