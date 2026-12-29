# Stockfish UI

Play White against Stockfish on a simple blue-and-gray chessboard. The board runs in your browser, and a small Python server runs the engine on your computer. Once installed, you can play offline.

![Stockfish UI showing the starting position with White at the bottom](docs/board.png)

## Run on Windows

You need Python 3.8 or newer available as `python`, a modern browser, and a 64-bit Windows PC with AVX2 support for the engine build below. The server uses only the Python standard library.

1. Download the [project ZIP](https://github.com/ansariamann/stockfish_UI/archive/refs/heads/main.zip) and extract it, or clone the repository.

   ```powershell
   git clone https://github.com/ansariamann/stockfish_UI.git
   cd stockfish_UI
   ```

2. Download the Windows x86-64 AVX2 build from the [official Stockfish 17.1 release](https://github.com/official-stockfish/Stockfish/releases/tag/sf_17.1). Extract the archive and place `stockfish-windows-x86-64-avx2.exe` beside this README.

   ```text
   stockfish_UI/
   ├── README.md
   ├── stockfish-windows-x86-64-avx2.exe
   └── chess_ui/
       ├── index.html
       ├── server.py
       └── start.bat
   ```

3. Double-click `chess_ui\start.bat`. Keep the terminal window open while you play. If the browser doesn't open automatically, visit [localhost:8765](http://localhost:8765).

To stop the server, press **Ctrl+C** in the terminal.

## Play

- Click or tap a white piece to show its legal moves. Select a destination to move, or select the same piece again to cancel.
- Stockfish plays Black at depth 15. A red outline marks a king in check.
- When a pawn reaches the last rank, choose a queen, rook, bishop, or knight.
- Press **Ctrl+Z** to undo your last move and the engine's reply. You can also undo while Stockfish is thinking.
- Refresh the page to start a new game. Games are stored in memory and disappear on refresh.

## Troubleshooting

If the board opens but Stockfish doesn't respond, check that the address starts with `http://localhost:8765`. Opening `index.html` directly skips the Python server. To see startup errors, run `python chess_ui/server.py` from the project folder.

If you use a different Stockfish build, update `SF_PATH` in [server.py](chess_ui/server.py) to match its executable filename.

## Credits

This independent interface communicates with [Stockfish](https://github.com/official-stockfish/Stockfish) through the Universal Chess Interface (UCI). The Stockfish developers distribute the engine under the [GNU GPL v3](https://github.com/official-stockfish/Stockfish/blob/sf_17.1/Copying.txt). Download the engine separately using the link above.
